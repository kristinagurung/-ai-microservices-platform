from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class TextSummarizationRequest(BaseModel):
    text: str = Field(..., description="Text to summarize", min_length=1)
    max_length: Optional[int] = Field(150, description="Maximum length of summary")
    min_length: Optional[int] = Field(50, description="Minimum length of summary")
    summary_type: Optional[str] = Field("abstractive", description="Type of summary: extractive or abstractive")

class TextSummarizationResponse(BaseModel):
    summary: str
    original_length: int
    summary_length: int
    compression_ratio: float
    timestamp: datetime = Field(default_factory=datetime.now)

class DocumentUploadRequest(BaseModel):
    file_content: str = Field(..., description="Base64 encoded file content or plain text")
    file_type: str = Field(..., description="File type: pdf, docx, txt")
    filename: str = Field(..., description="Original filename")

class QARequest(BaseModel):
    question: str = Field(..., description="Question to ask about the documents")
    document_ids: Optional[List[str]] = Field(None, description="Specific document IDs to search in")
    max_results: Optional[int] = Field(5, description="Maximum number of results to return")

class QAResponse(BaseModel):
    answer: str
    confidence_score: float
    sources: List[Dict[str, Any]]
    timestamp: datetime = Field(default_factory=datetime.now)

class LearningPathRequest(BaseModel):
    topic: str = Field(..., description="Main topic for learning path")
    skill_level: str = Field("beginner", description="Current skill level: beginner, intermediate, advanced")
    time_commitment: Optional[int] = Field(None, description="Available hours per week")
    learning_style: Optional[str] = Field("mixed", description="Learning style preference")
    goals: Optional[List[str]] = Field(None, description="Specific learning goals")

class LearningStep(BaseModel):
    step_number: int
    title: str
    description: str
    estimated_time: str
    resources: List[str]
    prerequisites: List[str]
    difficulty: str

class LearningPathResponse(BaseModel):
    topic: str
    total_duration: str
    difficulty_progression: str
    steps: List[LearningStep]
    additional_resources: List[str]
    timestamp: datetime = Field(default_factory=datetime.now)

class DocumentInfo(BaseModel):
    id: str
    filename: str
    file_type: str
    upload_timestamp: datetime
    chunk_count: int
    summary: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    timestamp: datetime = Field(default_factory=datetime.now)
    services: Dict[str, str]

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)