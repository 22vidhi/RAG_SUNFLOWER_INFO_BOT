import hashlib
import os
import shutil

from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_ollama import ChatOllama
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "faq.txt")
PERSIST_DIR = os.path.join(BASE_DIR, "chroma_db")
COLLECTION_NAME = "faq_chatbot_embeddings"
FAQ_HASH_PATH = os.path.join(PERSIST_DIR, ".faq_hash")
FALLBACK_ANSWER = "I don't know based on the provided information."


def _get_file_hash(path: str) -> str:
    hasher = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(8192)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def _build_vectorstore(embeddings: HuggingFaceEmbeddings, faq_hash: str) -> Chroma:
    os.makedirs(PERSIST_DIR, exist_ok=True)

    loader = TextLoader(DATA_PATH, encoding="utf-8")
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    docs = splitter.split_documents(documents)

    vectorstore = Chroma.from_documents(
        docs,
        embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIR,
    )
    vectorstore.persist()

    with open(FAQ_HASH_PATH, "w", encoding="utf-8") as f:
        f.write(faq_hash)

    return vectorstore


def _load_or_create_vectorstore() -> Chroma:
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"FAQ data file not found: {DATA_PATH}")

    faq_hash = _get_file_hash(DATA_PATH)
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    if os.path.exists(PERSIST_DIR) and any(os.scandir(PERSIST_DIR)):
        stored_hash = None
        if os.path.exists(FAQ_HASH_PATH):
            with open(FAQ_HASH_PATH, "r", encoding="utf-8") as f:
                stored_hash = f.read().strip()

        if stored_hash == faq_hash:
            existing_store = Chroma(
                collection_name=COLLECTION_NAME,
                persist_directory=PERSIST_DIR,
                embedding_function=embeddings,
            )

            try:
                existing_store.similarity_search("health check", k=1)
                return existing_store
            except Exception as exc:
                if "embedding with dimension" not in str(exc):
                    raise

        shutil.rmtree(PERSIST_DIR, ignore_errors=True)

    return _build_vectorstore(embeddings, faq_hash)


def create_rag_chain():
    vectorstore = _load_or_create_vectorstore()
    llm = ChatOllama(model="llama3", temperature=0.2)

    def ask(question: str) -> str:
        docs = vectorstore.similarity_search(question, k=3)

        if not docs:
            return FALLBACK_ANSWER

        context = "\n\n".join(doc.page_content for doc in docs)
        prompt = f"""
You are a Retrieval-Augmented Generation (RAG) assistant.
Use ONLY the provided context to answer the user's question.
If the context does not contain the answer, reply exactly:
"{FALLBACK_ANSWER}"
Do not hallucinate.
Do not assume.
Be precise and factual.

Context:
{context}

Question:
{question}

Answer:
"""

        response = llm.invoke(prompt)
        answer = response.content if hasattr(response, "content") else str(response)
        answer = answer.strip()

        if not answer:
            return FALLBACK_ANSWER

        normalized = answer.lower().strip("\"' .")
        if "don't know" in normalized or "do not know" in normalized:
            return FALLBACK_ANSWER

        return answer

    return ask
