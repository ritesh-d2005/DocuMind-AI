
from backend.retriever import retrieve_documents
from backend.llm import get_llm
from backend.prompt import rag_prompt
from backend.question_rewriter import rewrite_question


def format_context(documents):
    context_parts = []

    for doc in documents:
        page_number = doc.metadata.get("page", 0) + 1

        context_parts.append(
            f"[Page {page_number}]\n{doc.page_content}"
        )

    return "\n\n".join(context_parts)


def answer_question(
    question: str,
    chat_history: list = None,
    document_id: str = None
):
    if not document_id:
        raise ValueError("A document ID is required.")

    if chat_history is None:
        chat_history = []

    # Step 1: Rewrite the follow-up question
    standalone_question = rewrite_question(
        question,
        chat_history
    )

    # Step 2: Retrieve chunks only from the selected PDF
    relevant_documents = retrieve_documents(
        query=standalone_question,
        document_id=document_id,
        k=6
    )

    if not relevant_documents:
        return {
            "answer": "No relevant information was found in the selected document.",
            "sources": [],
            "rewritten_question": standalone_question
        }

    # Step 3: Prepare context
    context = format_context(relevant_documents)

    # Step 4: Prepare RAG prompt
    formatted_prompt = rag_prompt.format_messages(
        context=context,
        question=standalone_question
    )

    # Step 5: Generate answer
    llm = get_llm()
    response = llm.invoke(formatted_prompt)

    source_pages = sorted({
        doc.metadata.get("page", 0) + 1
        for doc in relevant_documents
    })

    return {
        "answer": response.content,
        "sources": source_pages,
        "rewritten_question": standalone_question
    }
