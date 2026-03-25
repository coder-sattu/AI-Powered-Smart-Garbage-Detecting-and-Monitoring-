import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

BASE_DIR = Path(__file__).resolve().parent.parent
PDF_DATA_DIR = os.path.join(BASE_DIR, 'pdf_data')
FAISS_DB_DIR = os.path.join(BASE_DIR, 'faiss_index')

class RAGBotPipeline:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vectorstore = None
        # Using active Llama 3.1 model
        self.llm = ChatGroq(model_name="llama-3.1-8b-instant", api_key=os.getenv("GROQ_API_KEY", "dummy_key_replace_me"))
        
        # Define prompt
        system_prompt = (
            "You are an assistant for question-answering tasks. "
            "Use the following pieces of retrieved context to answer the question. "
            "If you don't know the answer, say that you don't know. "
            "Use three sentences maximum and keep the answer concise.\n\n"
            "{context}"
        )
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}"),
        ])
        
        self.initialize_vector_db()

    def initialize_vector_db(self):
        """Build or load the vector database."""
        if os.path.exists(FAISS_DB_DIR) and os.listdir(FAISS_DB_DIR):
            print("Loading existing FAISS index from disk...")
            try:
                self.vectorstore = FAISS.load_local(FAISS_DB_DIR, self.embeddings, allow_dangerous_deserialization=True)
            except Exception as e:
                print(f"Error loading FAISS index: {e}. Rebuilding...")
                self.build_vector_db()
        else:
            print("No existing FAISS index found. Building from raw PDF data...")
            self.build_vector_db()

    def build_vector_db(self):
        """Load PDFs, create embeddings, and save FAISS index locally."""
        if not os.path.exists(PDF_DATA_DIR):
            os.makedirs(PDF_DATA_DIR)
            
        loader = PyPDFDirectoryLoader(PDF_DATA_DIR)
        documents = loader.load()
        
        if not documents:
            print(f"WARNING: No documents found in {PDF_DATA_DIR}. The knowledge base is empty.")
            return

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        splits = text_splitter.split_documents(documents)
        
        self.vectorstore = FAISS.from_documents(splits, self.embeddings)
        self.vectorstore.save_local(FAISS_DB_DIR)
        print("Successfully built and saved FAISS index to disk.")

    def ask(self, question: str) -> str:
        """Query the localized vector store and generate answer."""
        if not self.vectorstore:
            return "Knowledge base is empty. Please add PDFs to the pdf_data folder and restart the server."
            
        retriever = self.vectorstore.as_retriever()
        
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)

        rag_chain = (
            {"context": retriever | format_docs, "input": RunnablePassthrough()}
            | self.prompt
            | self.llm
            | StrOutputParser()
        )
        
        try:
            return rag_chain.invoke(question)
        except Exception as e:
            if "AuthenticationError" in str(e) or "dummy_key_replace_me" in os.getenv("GROQ_API_KEY", "dummy_key_replace_me"):
                return "Error: Please set a valid GROQ_API_KEY environment variable to use the LLM."
            return f"An error occurred: str({e})"

# Singleton instance
pipeline = RAGBotPipeline()
