from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

class GenerationStatus(str, Enum):
    PENDING = "pending"
    GENERATING_OUTLINE = "generating_outline"
    GENERATING_CHAPTERS = "generating_chapters"
    POLISHING = "polishing"
    CREATING_PDF = "creating_pdf"
    COMPLETED = "completed"
    FAILED = "failed"

class SubSection(BaseModel):
    title: str = Field(..., description="Subsection title")
    key_points: List[str] = Field(default_factory=list, description="Key discussion points")

class Chapter(BaseModel):
    chapter_number: int = Field(..., ge=1, le=20)
    title: str = Field(..., min_length=5, max_length=200)
    subsections: List[SubSection] = Field(default_factory=list)
    
    @validator('subsections')
    def validate_subsections(cls, v):
        if len(v) < 2 or len(v) > 6:
            raise ValueError("Each chapter must have 2-6 subsections")
        return v

class OutlineSchema(BaseModel):
    """Structured outline for the eBook"""
    book_title: str = Field(..., description="Main title of the eBook")
    subtitle: Optional[str] = Field(None, description="Subtitle if applicable")
    target_audience: str = Field(..., description="Who this book is for")
    key_themes: List[str] = Field(..., min_items=3, max_items=7)
    chapters: List[Chapter] = Field(..., min_items=10, max_items=12)
    tone: str = Field(..., description="Writing tone: professional, conversational, academic, etc.")
    
    @validator('chapters')
    def validate_chapter_count(cls, v):
        if len(v) < 10 or len(v) > 12:
            raise ValueError("Book must have 10-12 chapters")
        return v

class ChapterContent(BaseModel):
    """Generated content for a single chapter"""
    chapter_number: int
    title: str
    content: str = Field(..., min_length=1500, description="Full chapter content")
    word_count: int = Field(..., ge=1500, le=3000)
    subsection_contents: Dict[str, str] = Field(default_factory=dict)

class PolishedChapter(BaseModel):
    """Polished and validated chapter content"""
    chapter_number: int
    title: str
    content: str
    word_count: int
    tone_consistency_score: float = Field(..., ge=0.0, le=1.0)
    quality_checks: Dict[str, bool] = Field(default_factory=dict)

class EbookRequest(BaseModel):
    """User request to generate an eBook"""
    title: str = Field(..., min_length=5, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    target_audience: Optional[str] = Field(None)
    preferred_tone: Optional[str] = Field("professional")
    user_id: Optional[str] = Field(None)

class EbookResponse(BaseModel):
    """Response for eBook generation"""
    job_id: str
    status: GenerationStatus
    message: str
    outline: Optional[OutlineSchema] = None
    progress: float = Field(default=0.0, ge=0.0, le=100.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class CompleteEbook(BaseModel):
    """Final eBook structure"""
    metadata: OutlineSchema
    chapters: List[PolishedChapter]
    total_pages: int
    total_words: int
    pdf_url: Optional[str] = None
    generated_at: datetime = Field(default_factory=datetime.utcnow)

class JobStatus(BaseModel):
    """Status check response"""
    job_id: str
    status: GenerationStatus
    progress: float
    current_step: str
    estimated_completion: Optional[datetime] = None
    error: Optional[str] = None