import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path.cwd()))

from src.main import load_documents, initialize_qa_system, get_qa_chain, create_vector_store
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

def debug_chroma():
    docs_path = "docs/procedures"
    faqs_path = "data/faqs.json"
    
    print(f"Loading docs from {docs_path} and {faqs_path}")
    documents = load_documents(docs_path, faqs_path)
    print(f"Loaded {len(documents)} documents")
    
    embeddings = HuggingFaceEmbeddings(model_name="paraphrase-multilingual-MiniLM-L12-v2")
    
    print("Creating vector store...")
    vector_store = Chroma.from_documents(documents, embeddings)
    
    query = "Constancia de No Inhabilitado"
    print(f"Searching for: '{query}'")
    
    # Try direct similarity search
    results = vector_store.similarity_search(query, k=5)
    print(f"Found {len(results)} results")
    
    for i, res in enumerate(results):
        print(f"\nResult {i+1}:")
        print(f"Source: {res.metadata.get('source')}")
        print(f"Content: {res.page_content[:200]}...")
        
    # Try searching for a very specific word
    query2 = "Procuraduría"
    print(f"\nSearching for: '{query2}'")
    results2 = vector_store.similarity_search(query2, k=5)
    print(f"Found {len(results2)} results")
    for res in results2:
        print(f"Source: {res.metadata.get('source')} - {res.page_content[:50]}...")

if __name__ == "__main__":
    debug_chroma()
