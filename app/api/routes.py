from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends
from fastapi.responses import FileResponse
from typing import Optional
import uuid
import logging
from app.models import (
    EbookRequest, EbookResponse, JobStatus, 
    OutlineSchema, GenerationStatus
)
from app.services.ebook_service import EbookGenerationService
from app.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()

# Initialize service (singleton)
ebook_service = EbookGenerationService()

@router.post("/outline", response_model=OutlineSchema)
async def generate_outline(request: EbookRequest):
    """
    Generate only the eBook outline for preview/approval
    
    This allows users to review the structure before committing
    to full generation
    """
    try:
        outline = await ebook_service.generate_outline_only(request)
        return outline
    
    except Exception as e:
        logger.error(f"Outline generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate", response_model=EbookResponse)
async def generate_ebook(
    request: EbookRequest,
    background_tasks: BackgroundTasks
):
    """
    Start complete eBook generation process
    
    This is an async job that runs in the background.
    Use the returned job_id to check progress.
    """
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    
    # Initialize job tracking
    ebook_service._update_job_status(
        job_id,
        GenerationStatus.PENDING,
        0
    )
    
    # Start generation in background
    background_tasks.add_task(
        ebook_service.generate_ebook,
        request,
        job_id
    )
    
    return EbookResponse(
        job_id=job_id,
        status=GenerationStatus.PENDING,
        message="eBook generation started",
        progress=0
    )

@router.get("/status/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """
    Check the status of an eBook generation job
    
    Returns current progress, status, and any errors
    """
    
    job_info = ebook_service.get_job_status(job_id)
    
    if not job_info:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobStatus(
        job_id=job_id,
        status=job_info["status"],
        progress=job_info["progress"],
        current_step=job_info["status"].value,
        error=job_info.get("error")
    )

@router.get("/download/{job_id}")
async def download_ebook(job_id: str):
    """
    Download the generated PDF eBook
    
    Only available after generation is complete
    """
    
    # Check if job is complete
    job_info = ebook_service.get_job_status(job_id)
    
    if not job_info:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job_info["status"] != GenerationStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"eBook not ready. Current status: {job_info['status'].value}"
        )
    
    # Get PDF path
    pdf_path = f"./output/pdfs/{job_id}_*.pdf"
    
    import glob
    files = glob.glob(pdf_path)
    
    if not files:
        raise HTTPException(status_code=404, detail="PDF file not found")
    
    return FileResponse(
        files[0],
        media_type="application/pdf",
        filename=f"ebook_{job_id}.pdf"
    )

@router.get("/history/{user_id}")
async def get_user_history(user_id: str, limit: int = 10):
    """
    Get user's eBook generation history
    """
    
    try:
        history = await ebook_service.supabase.get_user_ebooks(user_id, limit)
        return {"ebooks": history}
    
    except Exception as e:
        logger.error(f"Failed to get user history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ebook/{job_id}")
async def get_ebook_details(job_id: str):
    """
    Get complete eBook details and metadata
    """
    
    try:
        ebook = await ebook_service.supabase.get_ebook_by_job_id(job_id)
        
        if not ebook:
            raise HTTPException(status_code=404, detail="eBook not found")
        
        return ebook
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get eBook details: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/regenerate-chapter/{job_id}/{chapter_number}")
async def regenerate_chapter(
    job_id: str,
    chapter_number: int,
    background_tasks: BackgroundTasks
):
    """
    Regenerate a specific chapter
    
    Useful if user is unsatisfied with a particular chapter
    """
    
    # Get existing eBook data
    ebook_data = await ebook_service.supabase.get_ebook_by_job_id(job_id)
    
    if not ebook_data:
        raise HTTPException(status_code=404, detail="eBook not found")
    
    # Extract outline
    outline = OutlineSchema(**ebook_data["metadata"])
    
    try:
        # Regenerate the chapter
        new_chapter = await ebook_service.generate_single_chapter(
            outline=outline,
            chapter_number=chapter_number
        )
        
        # Save updated chapter
        await ebook_service.supabase.save_chapter(job_id, new_chapter)
        
        return {
            "message": f"Chapter {chapter_number} regenerated successfully",
            "chapter": new_chapter.model_dump()
        }
    
    except Exception as e:
        logger.error(f"Chapter regeneration failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))