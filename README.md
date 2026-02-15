# RAG Chatbot (LangChain + ChromaDB + FastAPI + Streamlit)

This project implements a **Retrieval-Augmented Generation (RAG) chatbot** using:

- **LangChain** for retrieval + orchestration
- **ChromaDB** as the vector database
- **FAQ text file** (`data/faq.txt`) as the data source
- **FastAPI** to expose chatbot APIs
- **Streamlit** for a simple chat UI

## 1) Project Deliverables Covered

- ✅ Working codebase
- ✅ RAG chatbot using LangChain
- ✅ FAQ/custom document ingestion from `data/faq.txt`
- ✅ FastAPI integration (`/ask` endpoint)
- ✅ API documentation (`/docs` + `API_DOCUMENTATION.md`)
- ✅ Demo evidence (`DEMO_EVIDENCE.md`)

---

## 2) Project Structure

```text
backend/
  main.py              # FastAPI app
  rag_pipeline.py      # FAQ loading, embedding, Chroma retrieval, LLM response
frontend/
  app.py               # Streamlit chat UI (calls FastAPI)
data/
  faq.txt              # Your chatbot knowledge base
chroma_db/             # Persisted Chroma vector store
```

---

## 3) How It Works

1. `data/faq.txt` is loaded.
2. Text is split into chunks.
3. Chunks are embedded with `sentence-transformers/all-MiniLM-L6-v2`.
4. Embeddings are stored in persistent **ChromaDB** (`chroma_db/`).
5. On each question:
   - retriever gets relevant chunks from Chroma
   - context + question are sent to `llama3` (via Ollama)
   - answer is returned through API/UI

---

## 4) Prerequisites

- Python virtual environment available (`rag_env`)
- Dependencies installed from `requirements.txt`
- **Ollama** running locally with model pulled:

```bash
ollama pull llama3
```

---

## 5) Run the Project

### Start FastAPI backend

```bash
rag_env\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --log-level info
```

### Start Streamlit frontend

```bash
rag_env\Scripts\streamlit.exe run frontend\app.py --server.address 127.0.0.1 --server.port 8501
```

### Access URLs

- API root: `http://127.0.0.1:8000/`
- Swagger docs: `http://127.0.0.1:8000/docs`
- Streamlit UI: `http://127.0.0.1:8501/`

---

## 6) Example API Call

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"What is AI?\"}"
```

Response format:

```json
{
  "answer": "..."
}
```

See `API_DOCUMENTATION.md` for full endpoint details.




Great — here’s exactly how to run your project on Windows:

1. **Open terminal in project folder**
   - `e:\sunflowerlab_work\RAG_chatbot`

2. **(First time only) install dependencies**
   - `rag_env\Scripts\python.exe -m pip install -r requirements.txt`

3. **Make sure Ollama is running and model exists**
   - `ollama pull llama3`

4. **Start FastAPI backend (Terminal 1)**
   - `rag_env\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --log-level info`

5. **Start Streamlit frontend (Terminal 2)**
   - `rag_env\Scripts\streamlit.exe run frontend\app.py --server.address 127.0.0.1 --server.port 8501`

6. **Open in browser**
   - API docs: `http://127.0.0.1:8000/docs`
   - Chat UI: `http://127.0.0.1:8501`

Quick test API:
- `curl -X POST "http://127.0.0.1:8000/ask" -H "Content-Type: application/json" -d "{\"question\":\"What is the company name?\"}"`

Expected answer: **“The company name is The Sunflower Lab.”**

If you edit `data/faq.txt`, just restart backend — Chroma will auto-rebuild from the updated file.