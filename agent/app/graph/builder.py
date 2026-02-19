
from langgraph.graph import END, StateGraph

from app.graph.nodes import generate, grade, retrieve, rewrite, should_generate
from app.graph.state import RAGState


def build_rag_graph() -> StateGraph:
    """Построить LangGraph RAG граф.

    query → retrieve → grade → generate (если relevant)
                             → rewrite → retrieve (retry, max 3)
    """
    graph = StateGraph(RAGState)

    # Nodes
    graph.add_node("retrieve", retrieve)
    graph.add_node("grade", grade)
    graph.add_node("generate", generate)
    graph.add_node("rewrite", rewrite)

    # Edges
    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "grade")
    graph.add_conditional_edges("grade", should_generate, {
        "generate": "generate",
        "rewrite": "rewrite",
    })
    graph.add_edge("rewrite", "retrieve")
    graph.add_edge("generate", END)

    return graph.compile()
