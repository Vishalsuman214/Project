from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, List, Optional
from ..scheduler_utils import scheduler

router = APIRouter()

class CustomJobRequest(BaseModel):
    job_id: str
    delay_seconds: int
    callback_url: str
    payload: Optional[Dict] = {}

class JobStatus(BaseModel):
    job_id: str
    status: str  # "active", "completed", "cancelled", "failed"

@router.get("/status")
async def get_scheduler_status():
    """Get scheduler status and active jobs"""
    return {
        "status": "running",
        "check_interval_minutes": scheduler.check_interval,
        "active_jobs": scheduler.get_active_jobs(),
        "notification_service_url": scheduler.notification_service_url,
        "auth_service_url": scheduler.auth_service_url,
        "reminder_service_url": scheduler.reminder_service_url
    }

@router.post("/schedule-job")
async def schedule_custom_job(request: CustomJobRequest, background_tasks: BackgroundTasks):
    """Schedule a custom job"""
    try:
        # Check if job ID already exists
        if request.job_id in scheduler.get_active_jobs():
            raise HTTPException(status_code=400, detail=f"Job {request.job_id} already exists")

        # Schedule the job
        await scheduler.schedule_custom_job(
            request.job_id,
            request.delay_seconds,
            request.callback_url,
            request.payload
        )

        return {
            "success": True,
            "message": f"Job {request.job_id} scheduled successfully",
            "job_id": request.job_id,
            "delay_seconds": request.delay_seconds
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scheduling job: {str(e)}")

@router.delete("/jobs/{job_id}")
async def cancel_job(job_id: str):
    """Cancel a scheduled job"""
    try:
        success = scheduler.cancel_job(job_id)

        if success:
            return {
                "success": True,
                "message": f"Job {job_id} cancelled successfully"
            }
        else:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error cancelling job: {str(e)}")

@router.get("/jobs")
async def get_active_jobs():
    """Get list of active jobs"""
    try:
        jobs = scheduler.get_active_jobs()
        return {
            "active_jobs": jobs,
            "count": len(jobs)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting jobs: {str(e)}")

@router.post("/trigger-check")
async def trigger_reminder_check():
    """Manually trigger reminder check (for testing)"""
    try:
        # Run reminder check in background
        background_tasks = BackgroundTasks()
        background_tasks.add_task(scheduler.check_and_send_reminders)

        return {
            "success": True,
            "message": "Reminder check triggered"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error triggering check: {str(e)}")

@router.get("/health")
async def scheduler_health():
    """Health check for scheduler service"""
    return {
        "status": "healthy",
        "service": "scheduler",
        "active_jobs": len(scheduler.get_active_jobs())
    }
