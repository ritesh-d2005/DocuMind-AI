
from langchain_community.document_loaders import PyPDFLoader


def load_pdf(file_path: str):

    """
    Load a PDF file and extract its content page by page.

    Args:
        file_path: Path of the PDF file.

    Returns:
        A list of LangChain Document objects.
    """

    loader = PyPDFLoader(file_path)

    documents = loader.load()

    return documents
