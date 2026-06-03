from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from ..nlp_utils import parser

router = APIRouter()

class ParseRequest(BaseModel):
    text: str

class ParseResponse(BaseModel):
    title: str
    description: str
    reminder_time: str = None
    confidence: float

@router.post("/parse-reminder", response_model=ParseResponse)
async def parse_reminder(request: ParseRequest):
    """
    Parse natural language text to extract reminder information
    """
    try:
        result = parser.parse_reminder_text(request.text)

        # Convert datetime to ISO string if present
        reminder_time = None
        if result['reminder_time']:
            reminder_time = result['reminder_time'].isoformat()

        return ParseResponse(
            title=result['title'],
            description=result['description'],
            reminder_time=reminder_time,
            confidence=result['confidence']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing reminder: {str(e)}")

@router.get("/suggestions")
async def get_suggestions():
    """
    Get AI-powered reminder suggestions
    """
    # Placeholder for future AI suggestions
    suggestions = [
        "Don't forget to drink water every hour",
        "Time for your daily exercise routine",
        "Check your emails and respond to important ones",
        "Take a break and stretch for 5 minutes",
        "Review your goals for the day"
    ]

    return {"suggestions": suggestions}

@router.post("/analyze-text")
async def analyze_text(request: ParseRequest):
    """
    Analyze text for potential reminders and insights
    """
    try:
        result = parser.parse_reminder_text(request.text)

        analysis = {
            "parsed_reminder": result,
            "insights": [],
            "recommendations": []
        }

        # Add insights based on parsing results
        if result['confidence'] > 0.7:
            analysis["insights"].append("High confidence reminder detected")
        elif result['confidence'] < 0.3:
            analysis["insights"].append("Low confidence - may need manual review")

        if result['reminder_time']:
            analysis["insights"].append("Time-specific reminder detected")
        else:
            analysis["recommendations"].append("Consider adding a specific time")

        if not result['description']:
            analysis["recommendations"].append("Add more details to the reminder")

        return analysis

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing text: {str(e)}")
