import os
import re
import requests
import platform
from langchain_community.llms import Ollama
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain.chains import RetrievalQA

class SmartClient:
    def __init__(self):
        self.base_url = self._find_running_ollama()
        self.model_name = self._pick_best_model()

    def _find_running_ollama(self):
        """
        Tries to connect to Ollama on common addresses.
        Returns the first working URL.
        """
        candidates = [
            os.getenv("OLLAMA_BASE_URL"),         # 1. User override
            "http://host.docker.internal:11434",  # 2. Docker (Windows/Mac)
            "http://localhost:11434",             # 3. Localhost (Native or Linux Host)
            "http://172.17.0.1:11434"             # 4. Standard Docker Gateway
        ]
        
        print("Searching for Ollama server...")
        for url in candidates:
            if not url: continue
            try:
                response = requests.get(f"{url}/api/tags", timeout=1)
                if response.status_code == 200:
                    print(f"Found Ollama at: {url}")
                    return url
            except requests.exceptions.ConnectionError:
                continue
        
        raise ConnectionError("Could not find Ollama! Make sure the app is running.")

    def _pick_best_model(self):
        """
        Asks Ollama what models are installed and picks the best one
        based on hardware architecture.
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            data = response.json()
            installed_models = [m['name'].split(':')[0] for m in data['models']]
        except:
            return "llama3"

        is_arm = 'aarch64' in platform.machine() or 'arm' in platform.machine()
        
        if is_arm:
            preferences = ["phi3", "tinyllama", "qwen2", "mistral", "llama3"]
            print(f"⚙️ ARM Chip detected (Pi/Mac). Preferring efficient models.")
        else:
            preferences = ["llama3", "mistral", "gemma", "phi3"]
            print(f"⚙️ x86 Chip detected (PC). Preferring performance models.")

        for model in preferences:
            for installed in installed_models:
                if model in installed:
                    print(f"🧠 Selected AI Brain: {installed}")
                    return installed
        
        if installed_models:
            fallback = installed_models[0]
            print(f"⚠️ No preferred model found. Using fallback: {fallback}")
            return fallback
            
        raise ValueError("❌ No models found in Ollama! Run 'ollama run llama3' first.")

def load_llm():
    client = SmartClient()
    
    llm = Ollama(
        model=client.model_name,
        base_url=client.base_url
    )
    return llm

def sanitize_text(text):
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    text = re.sub(email_pattern, "[REDACTED_EMAIL]", text)
    phone_pattern = r'\b\d{10}\b|\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    text = re.sub(phone_pattern, "[REDACTED_PHONE]", text)
    return text

def create_vector_db(pdf_path):
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF not found at: {pdf_path}")
        
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    
    for doc in documents:
        doc.page_content = sanitize_text(doc.page_content)
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    texts = text_splitter.split_documents(documents)
    
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    db = Chroma.from_documents(texts, embeddings)
    return db

def get_qa_chain(db, llm):
    retriever = db.as_retriever(search_kwargs={"k": 2})
    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True
    )
    return chain