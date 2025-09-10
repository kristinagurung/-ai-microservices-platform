from fastapi import FastAPI, HTTPException, File, UploadFile, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.config.settings import settings
from backend.models.schemas import (
    TextSummarizationRequest, TextSummarizationResponse,
    QARequest, QAResponse, DocumentUploadRequest, DocumentInfo,
    LearningPathRequest, LearningPathResponse,
    HealthResponse, ErrorResponse
)
from backend.services.text_summarization import text_summarization_service
from backend.services.document_qa import document_qa_service
from backend.services.learning_path import learning_path_service
import logging
import uvicorn
import base64
from typing import List, Optional
from datetime import datetime
import traceback

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Microservices API",
    description="Modular AI microservices using Flowise and LangChain for text summarization, Q&A over documents, and dynamic learning path suggestions",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception handler: {exc}")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail=str(exc)
        ).dict()
    )

# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        return HealthResponse(
            status="healthy",
            services={
                "text_summarization": "operational",
                "document_qa": "operational", 
                "learning_path": "operational",
                "vector_db": "operational"
            }
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unhealthy")

# Text Summarization Endpoints
@app.post("/api/v1/summarize", response_model=TextSummarizationResponse)
async def summarize_text(request: TextSummarizationRequest):
    """Summarize text using abstractive or extractive methods"""
    try:
        logger.info(f"Summarization request received for text of length: {len(request.text)}")
        result = text_summarization_service.summarize_text(request)
        return result
    except Exception as e:
        logger.error(f"Error in summarization: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/summarize/batch")
async def batch_summarize(texts: List[str], max_length: int = 150, min_length: int = 50, summary_type: str = "abstractive"):
    """Batch summarize multiple texts"""
    try:
        request = TextSummarizationRequest(
            text="",  # Will be overridden
            max_length=max_length,
            min_length=min_length,
            summary_type=summary_type
        )
        results = text_summarization_service.batch_summarize(texts, request)
        return {"summaries": results}
    except Exception as e:
        logger.error(f"Error in batch summarization: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Document Q&A Endpoints
@app.post("/api/v1/documents/upload", response_model=DocumentInfo)
async def upload_document(request: DocumentUploadRequest):
    """Upload a document for Q&A"""
    try:
        logger.info(f"Document upload request: {request.filename}")
        result = document_qa_service.upload_document(request)
        return result
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/documents/upload-file", response_model=DocumentInfo)
async def upload_file(file: UploadFile = File(...)):
    """Upload a file directly for Q&A"""
    try:
        # Read file content
        content = await file.read()
        encoded_content = base64.b64encode(content).decode('utf-8')
        
        # Determine file type from filename
        file_type = file.filename.split('.')[-1].lower() if '.' in file.filename else 'txt'
        
        request = DocumentUploadRequest(
            file_content=encoded_content,
            file_type=file_type,
            filename=file.filename
        )
        
        result = document_qa_service.upload_document(request)
        return result
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/documents/qa", response_model=QAResponse)
async def ask_question(request: QARequest):
    """Ask a question about uploaded documents"""
    try:
        logger.info(f"Q&A request: {request.question}")
        result = document_qa_service.answer_question(request)
        return result
    except Exception as e:
        logger.error(f"Error in Q&A: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/documents", response_model=List[DocumentInfo])
async def list_documents():
    """List all uploaded documents"""
    try:
        documents = document_qa_service.list_documents()
        return documents
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/documents/{document_id}", response_model=DocumentInfo)
async def get_document(document_id: str):
    """Get information about a specific document"""
    try:
        document = document_qa_service.get_document_info(document_id)
        return document
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/v1/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document"""
    try:
        success = document_qa_service.delete_document(document_id)
        return {"success": success, "message": "Document deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/documents/{document_id}/summary")
async def generate_document_summary(document_id: str):
    """Generate a summary for a specific document"""
    try:
        summary = document_qa_service.generate_document_summary(document_id)
        return {"document_id": document_id, "summary": summary}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error generating document summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Learning Path Endpoints
@app.post("/api/v1/learning-path", response_model=LearningPathResponse)
async def generate_learning_path(request: LearningPathRequest):
    """Generate a dynamic learning path"""
    try:
        logger.info(f"Learning path request for topic: {request.topic}")
        result = learning_path_service.generate_learning_path(request)
        return result
    except Exception as e:
        logger.error(f"Error generating learning path: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/learning-path/recommendations")
async def get_learning_recommendations(topic: str, completed_steps: List[int]):
    """Get learning recommendations based on progress"""
    try:
        recommendations = learning_path_service.get_learning_recommendations(topic, completed_steps)
        return recommendations
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/learning-path/assessment")
async def assess_learning_progress(topic: str, self_assessment: dict):
    """Assess learning progress"""
    try:
        assessment = learning_path_service.assess_learning_progress(topic, self_assessment)
        return assessment
    except Exception as e:
        logger.error(f"Error assessing progress: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Additional utility endpoints
@app.get("/api/v1/info")
async def get_api_info():
    """Get API information"""
    return {
        "name": "AI Microservices API",
        "version": "1.0.0",
        "description": "Modular AI microservices using LangChain",
        "endpoints": {
            "text_summarization": "/api/v1/summarize",
            "document_qa": "/api/v1/documents",
            "learning_path": "/api/v1/learning-path"
        },
        "documentation": "/docs"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Microservices API",
        "documentation": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    logger.info(f"Starting AI Microservices API on {settings.api_host}:{settings.api_port}")
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level="info"
    )