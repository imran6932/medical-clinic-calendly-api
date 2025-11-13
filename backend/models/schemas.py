from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List


class PatientInfo(BaseModel):
    """Patient information for booking"""

    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    phone: str = Field(..., min_length=10, max_length=20)


class AvailabilityRequest(BaseModel):
    """Request for availability"""

    date: str = Field(..., description="Date in YYYY-MM-DD format")
    appointment_type: str = Field(
        ..., description="Type: consultation, followup, physical, special"
    )


class BookingRequest(BaseModel):
    """Request to book appointment"""

    appointment_type: str = Field(
        ..., description="Type: consultation, followup, physical, special"
    )
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    start_time: str = Field(..., description="Time in HH:MM format")
    patient: PatientInfo
    reason: Optional[str] = Field(None, max_length=500, description="Reason for visit")


class BookingResponse(BaseModel):
    """Response after booking is created"""

    booking_id: str = Field(
        ...,
        description="Unique booking identifier",
        examples={"example": "APPT-2025-ABC123"},
    )
    status: str
    confirmation_code: str = Field(
        ..., description="Booking confirmation code", examples={"example": "ABC123"}
    )
    details: dict


class AvailabilityResponse(BaseModel):
    """Available time slots response"""

    date: str
    available_slots: List[dict]


class ErrorResponse(BaseModel):
    """Error response"""

    status: str
    code: str
    message: str
