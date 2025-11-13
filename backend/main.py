import os
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging

# Load environment variables
from dotenv import load_dotenv

load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Medical Clinic Calendly Integration API",
    description="Mock Calendly API integration for appointment scheduling",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import from calendly_integration module
from backend.api.calendly_integration import (
    get_availability,
    book_appointment,
)

# Import models from schemas
from backend.models.schemas import (
    BookingRequest
)

# ============= Routes =============


@app.get("/api/calendly/availability")
async def get_availability_endpoint(
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    appointment_type: str = Query(
        ..., description="Type: consultation, followup, physical, specialist"
    ),
):
    """
    GET /api/calendly/availability
    Return available slots for a given date and appointment type

    Query Parameters:
    - date: Date in YYYY-MM-DD format (e.g., "2025-11-13")
    - appointment_type: Type of appointment (consultation, followup, physical, specialist)

    Response:
    - date: Date requested
    - available_slots: List of available time slots
    """
    try:
        logger.info(
            f"GET /api/calendly/availability - date={date}, type={appointment_type}"
        )
        response = get_availability(date, appointment_type)

        if response.get("status") == "error":
            raise HTTPException(status_code=400, detail=response.get("message"))

        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting availability: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.post("/api/calendly/book")
async def book_appointment_endpoint(request: BookingRequest):
    """
    POST /api/calendly/book
    Confirm a booking with sample patient data

    Request Body:
    {
        "appointment_type": "consultation",
        "date": "2025-11-13",
        "start_time": "10:00",
        "patient": {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1-555-0100"
        },
        "reason": "Annual checkup"
    }

    Response:
    {
        "booking_id": "APPT-2025-ABC123",
        "status": "confirmed",
        "confirmation_code": "ABC123",
        "details": {...}
    }
    """
    try:
        logger.info(f"POST /api/calendly/book - patient={request.patient.email}")
        response = book_appointment(
            appointment_type=request.appointment_type,
            date=request.date,
            start_time=request.start_time,
            patient_name=request.patient.name,
            patient_email=request.patient.email,
            patient_phone=request.patient.phone,
            reason=request.reason,
        )

        if response.get("status") == "error":
            raise HTTPException(status_code=400, detail=response.get("message"))

        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error booking appointment: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("BACKEND_PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
