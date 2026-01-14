import json
import os
import logging
from dotenv import load_dotenv, find_dotenv
from typing import List, Dict, Any, Union, TypeAlias
from pathlib import Path

# Imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import TextLoader
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

# Logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv(find_dotenv())

class SimpleChatbot:
    def __init__(self, vector_store, llm):
        self.vs = vector_store
        self.llm = llm

    def invoke(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        query = inputs.get("query", "")
        # Robust query cleaning
        search_query = query
        if "Pregunta actual:" in query: search_query = query.split("Pregunta actual:")[-1]
        elif "Question:" in query: search_query = query.split("Question:")[-1]
        search_query = search_query.strip(" ¿?\n\t\r")
        
        logger.info(f"Searching knowledge base for: '{search_query}'")
        
        # INCREASE K to 8 to find better matches
        hits = self.vs.similarity_search(search_query, k=8)
        
        # Check if any hit actually contains keywords from query
        # This is a basic keyword boost
        keywords = [w.lower() for w in search_query.split() if len(w) > 4]
        for i, hit in enumerate(hits):
            if any(k in hit.page_content.lower() for k in keywords):
                # Move to top if it has keywords
                hits.insert(0, hits.pop(i))
                break

        context_text = "\n---\n".join([d.page_content for d in hits[:5]])
        
        prompt = f"""Eres un asistente de atención ciudadana del Gobierno de Tlaxcala.
Tu objetivo es ayudar a los ciudadanos con sus dudas basándote únicamente en la información oficial proporcionada.

INFORMACIÓN OFICIAL (CONTEXTO):
{context_text}

PREGUNTA DEL CIUDADANO:
{query}

REGLAS:
1. Si la información está en el contexto, úsala para dar una respuesta detallada.
2. Si NO está en el contexto, dí amablemente que no tienes esa información específica y sugiere hablar con un agente.
3. Cita dependencias o sitios web mencionados.
4. Responde en un tono amable y servicial."""

        try:
            logger.info("Requesting Gemini response...")
            # Try with a small timeout/retry logic if needed, but for now just direct call
            response = self.llm.invoke(prompt)
            return {
                "result": response.content,
                "source_documents": hits
            }
        except Exception as e:
            logger.error(f"LLM Error: {e}")
            if hits:
                # Emergency fallback: use the best hit directly
                return {
                    "result": f"Lo siento, tengo problemas técnicos para generar una respuesta personalizada, pero encontré esto en mis registros:\n\n{hits[0].page_content}",
                    "source_documents": hits
                }
            return {
                "result": "Lo siento, estoy experimentando dificultades técnicas. Por favor intenta de nuevo más tarde.",
                "source_documents": []
            }

# Globals for api/main.py
qa_chain = None

def load_documents(docs_path: str = None, faqs_path: str = None) -> List[Document]:
    root = Path(__file__).parent.parent
    d_path = Path(docs_path) if docs_path else root / "docs" / "procedures"
    f_path = Path(faqs_path) if faqs_path else root / "data" / "faqs.json"
    
    docs = []
    if d_path.exists():
        for f in d_path.glob("*.md"):
            try: docs.extend(TextLoader(str(f), encoding='utf-8').load())
            except: pass
    if f_path.exists():
        try:
            with open(f_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for topic in data:
                    for m in topic.get('messages', []):
                        docs.append(Document(
                            page_content=f"Tramite/Tema: {topic.get('topic')}\nPregunta: {m['question']}\nRespuesta: {m['answer']}",
                            metadata={"source": str(f_path), "type": "faq"}
                        ))
        except: pass
    return docs

def create_vector_store(documents: List[Document]) -> Chroma:
    # Use a solid multilingual model
    embeddings = HuggingFaceEmbeddings(model_name="paraphrase-multilingual-MiniLM-L12-v2")
    return Chroma.from_documents(documents, embeddings)

def create_qa_chain(vs: Chroma) -> Any:
    # Use Gemini 1.5 Flash - it's faster and usually has better availability on free tiers
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.1
    )
    return SimpleChatbot(vs, llm)

def initialize_qa_system() -> bool:
    global qa_chain
    try:
        docs = load_documents()
        vs = create_vector_store(docs)
        qa_chain = create_qa_chain(vs)
        return True
    except Exception as e:
        logger.error(f"Failed init: {e}")
        return False

def handle_query(query: Any, chain: Any) -> Dict[str, Any]:
    q_dict = {"query": query} if isinstance(query, str) else query
    return chain.invoke(q_dict)

if __name__ == "__main__":
    if initialize_qa_system():
        print(handle_query("¿Cómo solicito la Constancia de No Inhabilitado?", qa_chain)["result"])
