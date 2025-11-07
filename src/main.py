import json
import os
import logging
from dotenv import load_dotenv, find_dotenv
from typing import List, Dict, Any, Union, TypeAlias

# Langchain imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.runnables import RunnableParallel, Runnable
from langchain_core.output_parsers import StrOutputParser
from langchain_community.document_loaders import TextLoader
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

# Type definitions
QueryResult: TypeAlias = Dict[str, Any]
ChainType: TypeAlias = Runnable[Dict[str, str], QueryResult]

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load the environment variables from .env file
ENV_FILE = find_dotenv()
if ENV_FILE:
    logger.info(f"Loading environment from: {ENV_FILE}")
    load_dotenv(ENV_FILE)
else:
    logger.warning(".env file not found")

def load_documents(docs_path: str, faqs_path: str) -> List[Document]:
    """
    Load documents from markdown files and FAQ JSON.
    
    Args:
        docs_path (str): Path to directory containing markdown documents
        faqs_path (str): Path to JSON file containing FAQs
        
    Returns:
        List[Document]: List of loaded documents with content and metadata
        
    Raises:
        FileNotFoundError: If either path is invalid
        json.JSONDecodeError: If FAQ JSON is malformed
    """
    documents: List[Document] = []
    
    logger.info(f"Loading documents from {docs_path}")
    # Load procedural documents
    for file_name in os.listdir(docs_path):
        if file_name.endswith(".md"):
            try:
                loader = TextLoader(os.path.join(docs_path, file_name), encoding='utf-8')
                documents.extend(loader.load())
                logger.debug(f"Loaded {file_name}")
            except Exception as e:
                logger.error(f"Error loading {file_name}: {e}")

    logger.info(f"Loading FAQs from {faqs_path}")
    # Load FAQs manually without using jq
    if os.path.exists(faqs_path):
        try:
            with open(faqs_path, 'r', encoding='utf-8') as f:
                faqs_data = json.load(f)
                for faq in faqs_data:
                    for message in faq.get('messages', []):
                        # Combine question and answer into a single document
                        content = f"Question: {message.get('question', '')}\nAnswer: {message.get('answer', '')}"
                        doc = Document(
                            page_content=content,
                            metadata={"source": faqs_path}
                        )
                        documents.append(doc)
            logger.debug(f"Loaded {len(faqs_data)} FAQ entries")
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing FAQ JSON: {e}")
            raise
        except Exception as e:
            logger.error(f"Error loading FAQs: {e}")
            raise
    else:
        logger.warning(f"FAQ file not found at {faqs_path}")
    
    logger.info(f"Total documents loaded: {len(documents)}")
    return documents

def create_vector_store(documents: List[Document]) -> Chroma:
    """
    Creates a ChromaDB vector store from the loaded documents.
    
    Args:
        documents (List[Document]): List of documents to embed and store
        
    Returns:
        Chroma: Initialized vector store with embedded documents
        
    Note:
        Uses the all-MiniLM-L6-v2 model for embeddings due to its good
        balance of performance and accuracy for Spanish text.
    """
    try:
        logger.info("Creating text splitter")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=50,
            separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
        )
        
        logger.info("Splitting documents")
        texts = text_splitter.split_documents(documents)
        logger.debug(f"Created {len(texts)} text chunks")

        logger.info("Initializing embeddings model")
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        logger.info("Creating vector store")
        vector_store = Chroma.from_documents(texts, embeddings)
        logger.info("Vector store creation complete")
        
        return vector_store
        
    except Exception as e:
        logger.error(f"Error creating vector store: {e}")
        raise

def create_qa_chain(vector_store: Chroma) -> Union[ChainType, 'FallbackQAChain']:
    """
    Creates a QA chain using the LangChain 1.0+ API with Google's Gemini model.
    
    Args:
        vector_store (Chroma): The vector store to use for retrieving relevant documents
        
    Returns:
        Union[ChainType, FallbackQAChain]: A QA chain that can process queries
        
    Notes:
        Uses gemini-2.0-flash-exp for faster responses while maintaining quality.
        Falls back to basic retrieval if Google API is unavailable.
    """
    try:
        gemini_api_key = os.getenv("GOOGLE_API_KEY")
        logger.info(f"API Key present: {'Yes' if gemini_api_key else 'No'}")
        
        if not gemini_api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        # Create the LLM instance with Spanish language settings
        logger.info("Initializing Gemini model")
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=gemini_api_key,
            temperature=0.7,
            top_p=0.95,
            top_k=40
        )
        
        # Create the retriever
        logger.info("Creating retriever")
        retriever = vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={
                "k": 3
            }
        )
        
        # Define chain components
        def get_context_docs(inputs: Dict[str, Any]) -> List[Document]:
            query = str(inputs.get('query', ''))
            return retriever.invoke(query)

        def get_query(inputs: Dict[str, Any]) -> str:
            return str(inputs.get('query', ''))

        def process_llm_response(inputs: Dict[str, Any]) -> str:
            query = str(inputs.get('query', ''))
            context_docs = inputs.get('context_docs', [])
            context_text = '\n'.join(
                str(doc.page_content) for doc in context_docs
                if isinstance(doc, Document)
            )
            
            prompt = f"""
            Instrucción: Eres un asistente de servicio ciudadano del estado de Tlaxcala. 
            Usa la siguiente información para responder a la pregunta del usuario.
            
            Contexto: {context_text}
            
            Pregunta: {query}
            
            Responde de manera clara, profesional y precisa, citando la información relevante.
            """
            
            response = llm.invoke(prompt)
            return str(StrOutputParser().invoke(response))

        # Create the QA chain
        logger.info("Creating QA chain")
        qa_chain = RunnableParallel({
            "context_docs": get_context_docs,
            "query": get_query,
            "result": process_llm_response,
            "source_documents": get_context_docs
        })
        
        # Validate chain with a test query
        logger.info("Testing QA chain")
        test_result = qa_chain.invoke({"query": "prueba del sistema"})
        logger.info(f"QA chain test result: {test_result.get('result', '')}")
        logger.info("QA chain creation successful")
        
        return qa_chain
        
    except Exception as e:
        logger.error(f"Google Generative AI failed: {e}")
        logger.warning("Falling back to basic retrieval mechanism")
        return FallbackQAChain(vector_store)

class FallbackQAChain:
    """
    A fallback QA chain that returns predefined responses when Google APIs are unavailable.
    Uses basic document retrieval and templated responses.
    """
    
    def __init__(self, vector_store: Chroma):
        """
        Initialize the fallback chain.
        
        Args:
            vector_store (Chroma): Vector store to use for document retrieval
        """
        self.vector_store = vector_store
        self.retriever = vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={
                "k": 3,
                "include_metadata": True
            }
        )
        logger.info("Fallback QA chain initialized")
    
    def format_response(self, docs: List[Document]) -> str:
        """
        Format retrieved documents into a readable response.
        
        Args:
            docs (List[Document]): List of retrieved documents
            
        Returns:
            str: Formatted response
        """
        if not docs:
            return ("Lo siento, estoy experimentando dificultades técnicas y no puedo encontrar "
                   "información relevante para responder a su pregunta. Por favor, contacte a un "
                   "agente humano para recibir asistencia.")
            
        # Use the most relevant document
        doc = docs[0]
        content = doc.page_content.strip()
        
        # Format based on content type
        if "Question:" in content and "Answer:" in content:
            # FAQ format
            return content
        else:
            # Regular document
            return (f"Basado en la documentación disponible:\n\n"
                   f"{content[:500]}...")  # Limit length
    
    def __call__(self, inputs: Union[str, Dict[str, str]], **kwargs) -> QueryResult:
        """
        Process a query and return a response.
        
        Args:
            inputs (Union[str, Dict[str, str]]): Query string or input dictionary
            **kwargs: Additional arguments
            
        Returns:
            QueryResult: Response dictionary with result and sources
        """
        try:
            # Handle both string and dict inputs
            if isinstance(inputs, str):
                query = inputs
            else:
                query = inputs.get("query", "")
                
            logger.info(f"Processing fallback query: {query}")
            
            # Retrieve relevant documents
            docs = self.retriever.invoke(query)
            logger.debug(f"Retrieved {len(docs)} documents")
            
            # Format response
            result = self.format_response(docs)
            
            return {
                "result": result,
                "source_documents": docs
            }
            
        except Exception as e:
            logger.error(f"Error in fallback chain: {e}")
            return {
                "result": ("Lo siento, estoy experimentando dificultades técnicas. "
                          "Por favor, intente más tarde o contacte a un agente humano."),
                "source_documents": []
            }
    
    def invoke(self, inputs: Union[str, Dict[str, str]], **kwargs) -> QueryResult:
        """
        Alias for __call__ to match LangChain interface.
        """
        return self(inputs, **kwargs)

def handle_query(query: Union[str, Dict[str, str]], qa_chain: Union[ChainType, 'FallbackQAChain']) -> QueryResult:
    """
    Handle a user query and return a structured response.
    
    Args:
        query (Union[str, Dict[str, str]]): The user's question as a string or dict
        qa_chain (Union[ChainType, FallbackQAChain]): The QA chain to use
        
    Returns:
        QueryResult: Response dictionary with result and source_documents
        
    Notes:
        The result includes the answer and may have source documents attached.
    """
    try:
        logger.info(f"Processing query: {query}")
        
        # Ensure query is in the correct format
        query_dict = {"query": query} if isinstance(query, str) else query
        result = qa_chain.invoke(query_dict)
        
        # Check if we have any source documents
        source_docs = result.get("source_documents", [])
        if not source_docs:
            logger.warning("No source documents found for query")
            return {
                "result": ("Lo siento, no puedo responder a su pregunta con la información "
                          "disponible. ¿Le gustaría ser conectado con un agente humano?"),
                "source_documents": []
            }
        
        # Get answer and source
        answer = result.get("result", "").strip()
        
        # Check answer quality
        if len(answer) < 20:  # Very short answers might indicate poor quality
            logger.warning("Answer too short, suggesting human handoff")
            return {
                "result": ("No estoy seguro de tener suficiente información para "
                          "responder adecuadamente. ¿Le gustaría hablar con un agente humano?"),
                "source_documents": source_docs
            }
        
        logger.info("Query processed successfully")
        return {
            "result": answer,
            "source_documents": source_docs
        }
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        return {
            "result": ("Estamos experimentando alta demanda y no podemos procesar su solicitud. "
                      "Por favor, intente más tarde o contacte a un agente humano."),
            "source_documents": []
        }

# Global variable for the QA chain
qa_chain = None

def get_qa_chain():
    """Get the initialized QA chain or raise an exception if not initialized"""
    global qa_chain
    if qa_chain is None:
        raise RuntimeError("QA system not initialized. Call initialize_qa_system() first.")
    return qa_chain

def initialize_qa_system() -> bool:
    """
    Initialize the QA system with documents, vector store, and chain.
    Returns True if initialization was successful, False otherwise.
    """
    global qa_chain
    
    try:
        # Configure paths
        base_path = os.path.dirname(os.path.abspath(__file__))
        docs_path = os.path.join(os.path.dirname(base_path), "docs", "procedures")
        faqs_path = os.path.join(os.path.dirname(base_path), "data", "faqs.json")
        
        logger.info("Starting Chatbot de Atención Ciudadana de Tlaxcala")
        logger.info(f"Using docs path: {docs_path}")
        logger.info(f"Using FAQs path: {faqs_path}")

        # Initialize system
        logger.info("Loading documents")
        documents = load_documents(docs_path, faqs_path)
        if not documents:
            logger.error("No documents were loaded")
            return False
        
        logger.info("Creating vector store")
        vector_store = create_vector_store(documents)
        
        logger.info("Initializing QA chain")
        qa_chain = create_qa_chain(vector_store)
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize QA system: {e}")
        return False

def main() -> None:
    """
    Main function to run the chatbot interactive session.
    
    The chatbot loads documents, creates a vector store, and processes user queries
    using either the Gemini model or a fallback mechanism.
    """
    try:
        # Initialize the QA system
        initialize_qa_system()
        
        # Configure paths
        base_path = os.path.dirname(os.path.abspath(__file__))
        docs_path = os.path.join(os.path.dirname(base_path), "docs", "procedures")
        faqs_path = os.path.join(os.path.dirname(base_path), "data", "faqs.json")
        
        logger.info("Starting Chatbot de Atención Ciudadana de Tlaxcala")
        logger.info(f"Using docs path: {docs_path}")
        logger.info(f"Using FAQs path: {faqs_path}")

        # Initialize system
        logger.info("Loading documents")
        documents = load_documents(docs_path, faqs_path)
        
        logger.info("Creating vector store")
        vector_store = create_vector_store(documents)
        
        logger.info("Initializing QA chain")
        qa_chain = create_qa_chain(vector_store)
        
        # User interface
        print("\n" + "="*50)
        print("Chatbot de Atención Ciudadana de Tlaxcala")
        print("Escriba sus preguntas y recibirá respuestas instantáneas.")
        print("Escriba 'salir' para terminar la sesión.")
        print("="*50 + "\n")
        
        # Conversation management
        conversation_history: List[tuple[str, str]] = []
        MAX_HISTORY = 5
        
        while True:
            try:
                query = input("\nIngrese su pregunta: ").strip()
                
                if not query:
                    print("Por favor ingrese una pregunta.")
                    continue
                    
                if query.lower() == 'salir':
                    print("\nGracias por usar el servicio de atención ciudadana. ¡Hasta luego!")
                    break
                
                # Build query with conversation context
                if conversation_history:
                    context = "Historial de conversación reciente:\n"
                    recent_history = conversation_history[-MAX_HISTORY:]
                    for i, (prev_query, prev_response) in enumerate(recent_history, 1):
                        context += f"Pregunta {i}: {prev_query}\n"
                        context += f"Respuesta {i}: {prev_response}\n\n"
                    
                    full_query = f"{context}\nPregunta actual: {query}"
                else:
                    full_query = query
                
                # Process query
                logger.info("Processing user query")
                response = handle_query({"query": full_query}, qa_chain)
                
                # Format and display response
                result = response.get('result', '')
                print("\nRespuesta:", result)
                
                # Get source if available
                source_docs = response.get('source_documents', [])
                if source_docs:
                    source = source_docs[0].metadata.get('source')
                    if source and os.path.isfile(source):
                        source_name = os.path.basename(source)
                        print(f"Fuente: {source_name}")
                
                if len(result.strip()) < 20:  # Short answer suggests potential issues
                    print("\n[!] Esta consulta puede requerir atención de un agente humano.")
                
                # Update conversation history
                conversation_history.append((query, result))
                
            except KeyboardInterrupt:
                print("\n\nSesión interrumpida. ¡Hasta luego!")
                break
                
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                print("\nOcurrió un error inesperado. Por favor intente de nuevo.")
                continue
                
    except Exception as e:
        logger.critical(f"Critical error in main: {e}")
        print("\nError crítico del sistema. Por favor contacte al administrador.")
        raise

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.critical(f"Application crashed: {e}")
        print("\nEl sistema no pudo iniciar. Por favor contacte al soporte técnico.")
