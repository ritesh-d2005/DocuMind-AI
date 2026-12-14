
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents):
    """
    Split extracted PDF documents into smaller text chunks.

    Args:
        documents: List of LangChain Document objects.

    Returns:
        List of smaller LangChain Document objects.
    """

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    return chunks
