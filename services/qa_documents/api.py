"""
Q&A over Documents Service API
Enables question answering over uploaded documents using RAG (Retrieval Augmented Generation)
"""
import os
import uuid
import uvicorn
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Optional
import logging
from .document_processor import DocumentProcessor
from .vector_store import VectorStoreManager
from .qa_engine import QAEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Q&A over Documents Service",
    description="Question answering over uploaded documents using RAG",
    version="1.0.0"
)

# Initialize services
doc_processor = DocumentProcessor()
vector_store = VectorStoreManager()
qa_engine = QAEngine(vector_store)

class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    chunk_count: int
    message: str

class QuestionRequest(BaseModel):
    question: str
    document_id: Optional[str] = None  # If None, search all documents
    max_results: Optional[int] = 3

class AnswerResponse(BaseModel):
    answer: str
    confidence: float
    sources: List[dict]
    document_id: Optional[str] = None

class DocumentListResponse(BaseModel):
    documents: List[dict]
    total_count: int

@app.get("/")
async def root():
    return {
        "service": "Q&A over Documents Service",
        "description": "Question answering over uploaded documents using RAG",
        "endpoints": [
            "/health",
            "/upload-document",
            "/ask",
            "/documents",
            "/documents/{document_id}"
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "qa-documents"}

@app.post("/upload-document", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a document for Q&A
    """
    try:
        logger.info(f"Processing document upload: {file.filename}")
        
        # Validate file type
        allowed_types = ['.pdf', '.docx', '.txt']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_types)}"
            )
        
        # Generate unique document ID
        document_id = str(uuid.uuid4())
        
        # Extract text from document
        text_content = await doc_processor.process_document(file)
        
        if len(text_content.strip()) == 0:
            raise HTTPException(status_code=400, detail="Document contains no readable text")
        
        # Process and store in vector database
        chunk_count = await vector_store.add_document(
            document_id=document_id,
            text=text_content,
            metadata={
                "filename": file.filename,
                "file_type": file_extension,
                "upload_timestamp": str(uuid.uuid1().time)
            }
        )
        
        logger.info(f"Document {document_id} processed successfully with {chunk_count} chunks")
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            status="processed",
            chunk_count=chunk_count,
            message=f"Document uploaded and processed successfully. {chunk_count} text chunks created."
        )
        
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Document upload failed: {str(e)}")

@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question about uploaded documents
    """
    try:
        logger.info(f"Processing question: {request.question[:100]}...")
        
        if len(request.question.strip()) == 0:
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Generate answer using QA engine
        result = await qa_engine.answer_question(
            question=request.question,
            document_id=request.document_id,
            max_results=request.max_results
        )
        
        return AnswerResponse(
            answer=result["answer"],
            confidence=result["confidence"],
            sources=result["sources"],
            document_id=request.document_id
        )
        
    except Exception as e:
        logger.error(f"Error processing question: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Question processing failed: {str(e)}")

@app.get("/documents", response_model=DocumentListResponse)
async def list_documents():
    """
    List all uploaded documents
    """
    try:
        documents = await vector_store.list_documents()
        return DocumentListResponse(
            documents=documents,
            total_count=len(documents)
        )
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")

@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """
    Delete a document and its associated data
    """
    try:
        success = await vector_store.delete_document(document_id)
        if success:
            return {"message": f"Document {document_id} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Document not found")
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(e)}")

@app.get("/documents/{document_id}")
async def get_document_info(document_id: str):
    """
    Get information about a specific document
    """
    try:
        doc_info = await vector_store.get_document_info(document_id)
        if doc_info:
            return doc_info
        else:
            raise HTTPException(status_code=404, detail="Document not found")
    except Exception as e:
        logger.error(f"Error getting document info: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get document info: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8002, reload=True)