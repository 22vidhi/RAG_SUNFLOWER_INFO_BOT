from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.rag_pipeline import create_rag_chain

app = FastAPI(
    title="RAG Chatbot API",
    description="FastAPI service for a LangChain-based RAG chatbot backed by ChromaDB and FAQ text data.",
    version="1.0.0",
)

qa_chain = create_rag_chain()


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str


@app.get("/")
def home():
    return {"message": "RAG Chatbot API is running!"}


@app.post("/ask", response_model=QueryResponse)
def ask_question(request: QueryRequest):
    try:
        response = qa_chain(request.question)
        return {"answer": response}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to generate response: {exc}")
