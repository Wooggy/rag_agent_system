import json
import uuid

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.graph.builder import build_rag_graph
from app.graph.state import RAGState
from app.ingestion.chunker import SmartChunker
from app.ingestion.embedder import EmbedderClient
from app.ingestion.loader import DocumentLoader
from app.llm.client import OllamaClient
from app.retriever.hybrid import HybridRetriever
from app.schemas.ingest import ChunkResult, IngestRequest, IngestResponse
from app.schemas.query import QueryRequest, QueryResponse, SourceInfo
from app.schemas.search import SearchRequest, SearchResponse, SearchResult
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


def _build_sources(documents: list[dict]) -> list[SourceInfo]:
    """Преобразовать документы из графа в список SourceInfo."""
    return [
        SourceInfo(
            chunk_id=doc["chunk_id"],
            document_id=doc["document_id"],
            content=doc["content"],
            relevance_score=doc.get("relevance_score", 0.0),
        )
        for doc in documents
    ]


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """RAG query: retrieve → grade → generate (с self-correction)."""
    graph = build_rag_graph()

    initial_state: RAGState = {
        "query": request.query,
        "module_id": request.module_id,
        "folder_id": request.folder_id,
        "documents": [],
        "relevant": False,
        "answer": "",
        "retries": 0,
    }

    result = await graph.ainvoke(initial_state)

    return QueryResponse(
        answer=result["answer"],
        sources=_build_sources(result["documents"]),
        query=result["query"],
        retries=result["retries"],
    )


@router.post("/query/stream")
async def query_stream(request: QueryRequest):
    """RAG query со стримингом ответа (SSE).

    Retrieve → grade → rewrite loop, затем стриминг генерации.
    Events: source (JSON), token (text), done (JSON).
    """
    from app.graph.nodes import (
        GENERATE_PROMPT,
        MAX_RETRIES,
        grade,
        retrieve,
        rewrite,
        should_generate,
    )

    async def event_stream():
        state: RAGState = {
            "query": request.query,
            "module_id": request.module_id,
            "folder_id": request.folder_id,
            "documents": [],
            "relevant": False,
            "answer": "",
            "retries": 0,
        }

        # Retrieve → grade → rewrite loop
        while True:
            state = await retrieve(state)
            state = await grade(state)

            decision = should_generate(state)
            if decision == "generate":
                break
            state = await rewrite(state)

        # Sources
        sources = _build_sources(state["documents"])
        yield f"event: sources\ndata: {json.dumps([s.model_dump() for s in sources])}\n\n"

        # Stream generation
        llm = OllamaClient()
        context = "\n---\n".join(d["content"] for d in state["documents"])
        prompt = GENERATE_PROMPT.format(context=context, query=state["query"])

        async for token in llm.generate_stream(prompt):
            payload = json.dumps({"token": token})
            yield f"event: token\ndata: {payload}\n\n"

        # Done
        done_data = json.dumps({
            "query": state["query"],
            "retries": state["retries"],
        })
        yield f"event: done\ndata: {done_data}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """Прямой поиск по базе знаний без LLM генерации."""
    retriever = HybridRetriever()
    documents = await retriever.retrieve(
        query=request.query,
        module_id=request.module_id,
        folder_id=request.folder_id,
        limit=request.limit,
    )

    results = [
        SearchResult(
            chunk_id=doc["chunk_id"],
            document_id=doc["document_id"],
            content=doc["content"],
            relevance_score=doc.get("relevance_score", 0.0),
        )
        for doc in documents
    ]

    return SearchResponse(results=results, query=request.query)
