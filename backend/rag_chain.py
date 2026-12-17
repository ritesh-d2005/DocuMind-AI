
from backend.retriever import retrieve_documents
from backend.llm import get_llm
from backend.prompt import rag_prompt


def format_context(documents):
    """
    Convert retrieved documents into a single context string.
    Include page numbers for source references.
    """

    context_parts = []

    for doc in documents:
        page_number = doc.metadata.get("page", 0) + 1

        context_parts.append(
            f"[Page {page_number}]\n{doc.page_content}"
        )

    return "\n\n".join(context_parts)


def answer_question(question: str):
    """
    Retrieve relevant chunks and generate an answer using the LLM.
    """

    # Step 1: Retrieve relevant document chunks
    relevant_documents = retrieve_documents(question, k=4)

    if not relevant_documents:
        return {
            "answer": "No relevant information was found in the uploaded documents.",
            "sources": []
        }

    # Step 2: Convert retrieved chunks into context
    context = format_context(relevant_documents)

    # Step 3: Create the prompt
    formatted_prompt = rag_prompt.format_messages(
        context=context,
        question=question
    )

    # Step 4: Initialize the LLM
    llm = get_llm()

    # Step 5: Generate the answer
    response = llm.invoke(formatted_prompt)

    # Step 6: Extract source page numbers
    source_pages = sorted({
        doc.metadata.get("page", 0) + 1
        for doc in relevant_documents
    })

    return {
        "answer": response.content,
        "sources": source_pages
    }
