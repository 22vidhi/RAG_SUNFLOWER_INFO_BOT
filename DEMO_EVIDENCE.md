# Demo Evidence (Screenshots/Video Substitute)

This file captures reproducible evidence that the RAG chatbot is working end-to-end using `data/faq.txt` and ChromaDB.

---

## 1) Services Running

- FastAPI backend: `http://127.0.0.1:8000`
- Streamlit frontend: `http://127.0.0.1:8501`

Port checks (observed):

- `127.0.0.1:8000` LISTENING
- `127.0.0.1:8501` LISTENING

---

## 2) API Health Check Evidence

Request:

```http
GET http://127.0.0.1:8000/
```

Observed response:

```json
{
  "message": "RAG Chatbot API is running!"
}
```

---

## 3) Retrieval + Answer Evidence

### Query A

Request:

```json
POST /ask
{
  "question": "What is AI?"
}
```

Observed response (200):

```json
{
  "answer": "AI stands for Artificial Intelligence..."
}
```

### Query B

Request:

```json
POST /ask
{
  "question": "Does The Sunflower Lab provide chatbots?"
}
```

Observed response (200):

```json
{
  "answer": "Yes."
}
```

---

## 4) Data/Storage Evidence

- Source file used: `data/faq.txt`
- Vector DB persistence path: `chroma_db/`
- Collection configured in code: `faq_chatbot_embeddings`

This confirms the chatbot is using the provided FAQ text file as its retrieval knowledge base.
