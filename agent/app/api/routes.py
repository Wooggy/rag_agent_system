import uuid

from fastapi import APIRouter, HTTPException

from app.ingestion.chunker import SmartChunker
from app.ingestion.embedder import EmbedderClient
from app.ingestion.loader import DocumentLoader
from app.schemas.ingest import ChunkResult, IngestRequest, IngestResponse
from app.services.qdrant import QdrantService

router = APIRouter(tags=["agent"])


@router.post("/ingest", response_model=IngestResponse)
async def ingest_document(request: IngestRequest):
    """Ingestion pipeline: parse → chunk → embed → Qdrant."""
    loader = DocumentLoader()
    chunker = SmartChunker()
    embedder = EmbedderClient()
    qdrant = QdrantService()

    # 1. Parse
    try:
        documents = loader.load(request.file_path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not documents:
        raise HTTPException(status_code=400, detail="No content extracted from document")

    # 2. Chunk (parent-child)
    chunk_pairs = chunker.chunk(documents)

    if not chunk_pairs:
        raise HTTPException(status_code=400, detail="No chunks generated")

    # 3. Embed child chunks + upsert to Qdrant
    all_results: list[ChunkResult] = []

    for pair in chunk_pairs:
        parent_id = str(uuid.uuid4())

        # Embed and upsert parent
        parent_vectors = await embedder.embed([pair.parent_content])
        parent_qdrant_ids = await qdrant.upsert(
            vectors=parent_vectors,
            payloads=[{
                "chunk_id": parent_id,
                "document_id": request.document_id,
                "module_id": request.module_id,
                "folder_id": request.folder_id,
                "chunk_type": "parent",
                "content": pair.parent_content,
                "chunk_order": pair.parent_order,
            }],
        )

        all_results.append(ChunkResult(
            chunk_id=parent_id,
            qdrant_id=parent_qdrant_ids[0],
            chunk_type="parent",
        ))

        # Embed and upsert children
        if pair.children:
            child_vectors = await embedder.embed(pair.children)
            child_payloads = []
            child_ids = []

            for j, child_content in enumerate(pair.children):
                child_id = str(uuid.uuid4())
                child_ids.append(child_id)
                child_payloads.append({
                    "chunk_id": child_id,
                    "parent_chunk_id": parent_id,
                    "document_id": request.document_id,
                    "module_id": request.module_id,
                    "folder_id": request.folder_id,
                    "chunk_type": "child",
                    "content": child_content,
                    "chunk_order": pair.parent_order,
                })

            child_qdrant_ids = await qdrant.upsert(
                vectors=child_vectors,
                payloads=child_payloads,
            )

            for child_id, qdrant_id in zip(child_ids, child_qdrant_ids):
                all_results.append(ChunkResult(
                    chunk_id=child_id,
                    qdrant_id=qdrant_id,
                    chunk_type="child",
                    parent_chunk_id=parent_id,
                ))

    parent_count = sum(1 for r in all_results if r.chunk_type == "parent")
    child_count = sum(1 for r in all_results if r.chunk_type == "child")

    return IngestResponse(
        document_id=request.document_id,
        total_chunks=len(all_results),
        parent_chunks=parent_count,
        child_chunks=child_count,
        chunks=all_results,
    )
