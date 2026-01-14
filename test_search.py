import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from src.main import load_documents, create_vector_store

def run():
    with open("search_results.txt", "w", encoding="utf-8") as out:
        out.write("Loading documents...\n")
        docs = load_documents()
        out.write(f"Loaded {len(docs)} documents.\n")

        out.write("Creating vector store...\n")
        vs = create_vector_store(docs)
        out.write("Vector store created.\n")

        query = "Constancia de No Inhabilitado"
        out.write(f"Searching for: '{query}'\n")
        hits = vs.similarity_search(query, k=5)
        out.write(f"Found {len(hits)} hits.\n")

        for i, hit in enumerate(hits):
            out.write(f"\n--- HIT {i+1} ---\n")
            out.write(f"Source: {hit.metadata.get('source')}\n")
            out.write(f"Content: {hit.page_content}\n")

if __name__ == "__main__":
    run()
