from pathlib import Path
from app.ingestion.loaders.pdf_loader import load_pdf

folder_path = Path("data/FMP (2)")


all_documents = []

for pdf_file in folder_path.rglob("*.pdf"):

    print(f"Processing: {pdf_file.name}")

    documents = load_pdf(str(pdf_file))
    all_documents.extend(documents)

print("\nTotal PDF pages extracted:", len(all_documents))
