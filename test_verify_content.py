import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from src.main import load_documents, create_vector_store

def run():
    print("Loading documents...")
    docs = load_documents()
    print(f"Loaded {len(docs)} documents.")

    found = False
    for doc in docs:
        if "Inhabilitado" in doc.page_content:
            print(f"FOUND 'Inhabilitado' in document: {doc.metadata.get('source')}")
            print(f"Content: {doc.page_content[:100]}...")
            found = True
    
    if not found:
        print("CRITICAL: 'Inhabilitado' NOT FOUND in any loaded document!")

if __name__ == "__main__":
    run()
