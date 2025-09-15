"""
Text Summarization Service API
Provides endpoints for summarizing text content using LangChain and LLMs
"""
import os
import uvicorn
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional
import logging
from .summarizer import TextSummarizer
from .document_processor import DocumentProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Text Summarization Service",
    description="AI-powered text summarization using LangChain",
    version="1.0.0"
)

# Initialize services
summarizer = TextSummarizer()
doc_processor = DocumentProcessor()

class TextSummaryRequest(BaseModel):
    text: str
    max_length: Optional[int] = 150
    style: Optional[str] = "concise"  # concise, detailed, bullet_points

class SummaryResponse(BaseModel):
    summary: str
    original_length: int
    summary_length: int
    compression_ratio: float

@app.get("/")
async def root():
    return {
        "service": "Text Summarization Service",
        "description": "AI-powered text summarization using LangChain",
        "endpoints": [
            "/health",
            "/summarize", 
            "/summarize-document"
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "text-summarization"}

@app.post("/summarize", response_model=SummaryResponse)
async def summarize_text(request: TextSummaryRequest):
    """
    Summarize text content
    """
    try:
        logger.info(f"Summarizing text of length: {len(request.text)}")
        
        if len(request.text.strip()) == 0:
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        if len(request.text) < 50:
            raise HTTPException(status_code=400, detail="Text too short to summarize (minimum 50 characters)")
        
        summary = await summarizer.summarize_text(
            text=request.text,
            max_length=request.max_length,
            style=request.style
        )
        
        original_length = len(request.text.split())
        summary_length = len(summary.split())
        compression_ratio = summary_length / original_length if original_length > 0 else 0
        
        return SummaryResponse(
            summary=summary,
            original_length=original_length,
            summary_length=summary_length,
            compression_ratio=compression_ratio
        )
        
    except Exception as e:
        logger.error(f"Error summarizing text: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")

@app.post("/summarize-document", response_model=SummaryResponse)
async def summarize_document(
    file: UploadFile = File(...),
    max_length: Optional[int] = 200,
    style: Optional[str] = "concise"
):
    """
    Summarize uploaded document (PDF, DOCX, TXT)
    """
    try:
        logger.info(f"Processing document: {file.filename}")
        
        # Validate file type
        allowed_types = ['.pdf', '.docx', '.txt']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_types)}"
            )
        
        # Process document to extract text
        text_content = await doc_processor.process_document(file)
        
        if len(text_content.strip()) == 0:
            raise HTTPException(status_code=400, detail="Document contains no readable text")
        
        if len(text_content) < 50:
            raise HTTPException(status_code=400, detail="Document text too short to summarize")
        
        # Summarize extracted text
        summary = await summarizer.summarize_text(
            text=text_content,
            max_length=max_length,
            style=style
        )
        
        original_length = len(text_content.split())
        summary_length = len(summary.split())
        compression_ratio = summary_length / original_length if original_length > 0 else 0
        
        return SummaryResponse(
            summary=summary,
            original_length=original_length,
            summary_length=summary_length,
            compression_ratio=compression_ratio
        )
        
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Document processing failed: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8001, reload=True)