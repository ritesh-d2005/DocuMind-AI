
from backend.retriever import retrieve_documents

query = "What is the future of artificial intelligence?"

documents = retrieve_documents(query, k=4)

for i, doc in enumerate(documents):

    print(f"\n--- Retrieved Chunk {i+1} ---")
    print("Page:", doc.metadata.get("page", 0) + 1)
    print("Content:", doc.page_content)
