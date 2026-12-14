
from backend.pdf_loader import load_pdf

documents = load_pdf("data/sample.pdf")

print("Total pages:", len(documents))

for document in documents[:2]:

    print("\nPage metadata:")
    print(document.metadata)

    print("\nExtracted content:")
    print(document.page_content[:500])
