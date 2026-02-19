from langchain_core.messages import HumanMessage, SystemMessage

from app.graph.state import RAGState
from app.llm.client import OllamaClient
from app.retriever.hybrid import HybridRetriever

MAX_RETRIES = 3

GRADING_PROMPT = """You are a relevance grader. Given a user question and retrieved documents,
determine if the documents contain information relevant to answering the question.

Answer only "yes" or "no".

Question: {query}

Documents:
{documents}

Are the documents relevant?"""

GENERATE_PROMPT = """Answer the user's question based on the provided context.
If the context doesn't contain enough information, say so honestly.
Answer in the same language as the question.

Context:
{context}

Question: {query}"""

REWRITE_PROMPT = """Rewrite the following query to improve search results.
Make it more specific and use different keywords.
Keep the same language.

Original query: {query}

Rewritten query:"""


async def retrieve(state: RAGState) -> RAGState:
    """Поиск документов по запросу."""
    retriever = HybridRetriever()
    documents = await retriever.retrieve(
        query=state["query"],
        module_id=state.get("module_id"),
        folder_id=state.get("folder_id"),
    )
    return {**state, "documents": documents}


async def grade(state: RAGState) -> RAGState:
    """Оценка релевантности найденных документов."""
    if not state["documents"]:
        return {**state, "relevant": False}

    llm = OllamaClient()
    docs_text = "\n---\n".join(d["content"] for d in state["documents"])

    response = await llm.generate(
        prompt=GRADING_PROMPT.format(
            query=state["query"],
            documents=docs_text,
        ),
    )

    relevant = "yes" in response.lower()
    return {**state, "relevant": relevant}


async def generate(state: RAGState) -> RAGState:
    """Генерация ответа на основе найденных документов."""
    llm = OllamaClient()
    context = "\n---\n".join(d["content"] for d in state["documents"])

    answer = await llm.generate(
        prompt=GENERATE_PROMPT.format(
            context=context,
            query=state["query"],
        ),
    )

    return {**state, "answer": answer}


async def rewrite(state: RAGState) -> RAGState:
    """Переформулирование запроса для повторного поиска."""
    llm = OllamaClient()

    new_query = await llm.generate(
        prompt=REWRITE_PROMPT.format(query=state["query"]),
    )

    return {
        **state,
        "query": new_query.strip(),
        "retries": state["retries"] + 1,
    }


def should_generate(state: RAGState) -> str:
    """Условный переход: generate или rewrite."""
    if state["relevant"]:
        return "generate"
    if state["retries"] >= MAX_RETRIES:
        return "generate"  # отвечаем с тем что есть
    return "rewrite"
