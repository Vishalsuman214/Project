from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from ..notification_utils import notification_manager

router = APIRouter()

class NotificationRequest(BaseModel):
    channel: str  # email, whatsapp, push
    recipient: str
    subject: str
    message: str
    priority: Optional[str] = "medium"
    sender_email: Optional[str] = None
    sender_password: Optional[str] = None
    phone_number: Optional[str] = None  # For WhatsApp fallback
    push_token: Optional[str] = None    # For push notifications
    data: Optional[Dict[str, str]] = None  # Additional data for push

class NotificationResponse(BaseModel):
    success: bool
    results: Dict[str, Any]
    message: str

class BulkNotificationRequest(BaseModel):
    notifications: List[NotificationRequest]

@router.post("/send", response_model=NotificationResponse)
async def send_notification(request: NotificationRequest, background_tasks: BackgroundTasks):
    """
    Send a single notification via specified channel
    """
    try:
        # Add to background tasks for async processing
        background_tasks.add_task(
            process_notification,
            request.channel,
            request.recipient,
            request.subject,
            request.message,
            request.sender_email,
            request.sender_password,
            request.phone_number,
            request.push_token,
            request.data
        )

        return NotificationResponse(
            success=True,
            results={"status": "queued"},
            message="Notification queued for processing"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error queuing notification: {str(e)}")

@router.post("/send-bulk")
async def send_bulk_notifications(request: BulkNotificationRequest, background_tasks: BackgroundTasks):
    """
    Send multiple notifications
    """
    try:
        for notification in request.notifications:
            background_tasks.add_task(
                process_notification,
                notification.channel,
                notification.recipient,
                notification.subject,
                notification.message,
                notification.sender_email,
                notification.sender_password,
                notification.phone_number,
                notification.push_token,
                notification.data
            )

        return {
            "success": True,
            "message": f"Queued {len(request.notifications)} notifications for processing"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error queuing bulk notifications: {str(e)}")

@router.post("/test-email")
async def test_email_credentials(request: NotificationRequest):
    """
    Test email credentials by sending a test notification
    """
    try:
        if request.channel != "email":
            raise HTTPException(status_code=400, detail="This endpoint is for email testing only")

        test_subject = "Test Email from Alertify"
        test_message = "This is a test email to verify your credentials are working correctly."

        result = await notification_manager.send_notification(
            "email",
            request.recipient,
            test_subject,
            test_message,
            sender_email=request.sender_email,
            sender_password=request.sender_password
        )

        return NotificationResponse(
            success=result.get('success', False),
            results=result,
            message="Test email sent" if result.get('success') else "Test email failed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error testing email: {str(e)}")

@router.get("/channels")
async def get_available_channels():
    """
    Get list of available notification channels
    """
    return {
        "channels": ["email", "whatsapp", "push"],
        "email": {
            "configured": bool(
                os.environ.get('SENDGRID_API_KEY') or
                (os.environ.get('SYSTEM_SENDER_EMAIL') and os.environ.get('SYSTEM_SENDER_PASSWORD'))
            )
        },
        "whatsapp": {
            "configured": bool(
                os.environ.get('TWILIO_ACCOUNT_SID') and
                os.environ.get('TWILIO_AUTH_TOKEN') and
                os.environ.get('TWILIO_WHATSAPP_NUMBER')
            )
        },
        "push": {
            "configured": bool(os.environ.get('FIREBASE_CREDENTIALS_PATH'))
        }
    }

async def process_notification(channel: str, recipient: str, subject: str, message: str,
                             sender_email: Optional[str] = None, sender_password: Optional[str] = None,
                             phone_number: Optional[str] = None, push_token: Optional[str] = None,
                             data: Optional[Dict[str, str]] = None):
    """
    Background task to process notification
    """
    try:
        result = await notification_manager.send_notification(
            channel=channel,
            recipient=recipient,
            subject=subject,
            message=message,
            sender_email=sender_email,
            sender_password=sender_password,
            phone_number=phone_number,
            push_token=push_token,
            data=data
        )

        print(f"✅ Notification processed: {result}")

    except Exception as e:
        print(f"❌ Notification processing failed: {e}")
