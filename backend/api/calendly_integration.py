import uuid
import logging
from typing import Optional, List, Dict
from datetime import datetime


logger = logging.getLogger(__name__)

# ============= Mock Database & Configuration =============

# Appointment Types with durations
APPOINTMENT_TYPES = {
    "consultation": {"name": "General Consultation", "duration_minutes": 30},
    "followup": {"name": "Follow-up", "duration_minutes": 15},
    "physical": {"name": "Physical Exam", "duration_minutes": 45},
    "special": {
        "name": "Specialist Consultation",
        "duration_minutes": 60,
    },
}

# Mock booked slots database (simulating already booked appointments)
BOOKED_SLOTS: Dict[str, Dict[str, List[str]]] = {}

# Mock bookings database (stores booking confirmations)
BOOKINGS_DB: List[Dict] = []


# ============= Mock Service Functions =============


def generate_time_slots() -> Dict[str, List[str]]:
    """
    Generate all available time slots for all appointment types based on their duration.
    Each appointment type generates slots at intervals matching its duration.

    Business hours: 9 AM to 5 PM (17:00)
    - consultation (30 min): Slots every 30 minutes
    - followup (15 min): Slots every 15 minutes
    - physical (45 min): Slots every 45 minutes
    - special (60 min): Slots every 60 minutes
    """
    all_slots = {}

    # Business hours: 9 AM to 8 PM (20:00)
    start_hour = 9
    end_hour = 20

    # Generate slots for each appointment type based on its duration
    for appt_type, appt_info in APPOINTMENT_TYPES.items():
        slots = []
        duration = appt_info["duration_minutes"]

        current_time = start_hour * 60  # Convert to minutes
        end_time = end_hour * 60

        while current_time + duration <= end_time:
            hours = current_time // 60
            minutes = current_time % 60
            slot_time = f"{hours:02d}:{minutes:02d}"
            slots.append(slot_time)
            current_time += duration  # Generate slots at interval matching duration

        all_slots[appt_type] = slots

    return all_slots


def calculate_end_time(start_time: str, duration: int) -> str:
    """Calculate end time based on start time and duration"""
    hours, minutes = map(int, start_time.split(":"))
    total_minutes = hours * 60 + minutes + duration
    end_hours = total_minutes // 60
    end_minutes = total_minutes % 60
    return f"{end_hours:02d}:{end_minutes:02d}"


def get_availability(date: str, appointment_type: str) -> Dict:
    """GET /api/calendly/availability - Return available slots"""

    # Validate inputs
    if not date or not appointment_type:
        return {
            "status": "error",
            "message": "Missing required parameters: date, appointment_type",
            "code": "INVALID_REQUEST",
        }

    if appointment_type not in APPOINTMENT_TYPES:
        return {
            "status": "error",
            "message": f"Invalid appointment type. Supported: {', '.join(APPOINTMENT_TYPES.keys())}",
            "code": "INVALID_APPOINTMENT_TYPE",
        }

    # Validate date format
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return {
            "status": "error",
            "message": "Invalid date format. Use YYYY-MM-DD",
            "code": "INVALID_DATE_FORMAT",
        }

    # Generate all possible slots for all appointment types
    all_slots_dict = generate_time_slots()

    # Get slots for the requested appointment type
    all_slots = all_slots_dict.get(appointment_type, [])

    if not all_slots:
        return {
            "status": "error",
            "message": "No slots available for this date",
            "code": "NO_SLOTS",
        }

    # Get booked slots for this date and type
    booked = BOOKED_SLOTS.get(date, {}).get(appointment_type, [])

    # Separate available and booked slots
    available_slots = []
    booked_slots_list = []

    duration = APPOINTMENT_TYPES[appointment_type]["duration_minutes"]

    for slot in all_slots:
        slot_info = {
            "start_time": slot,
            "end_time": calculate_end_time(slot, duration),
            "available": slot not in booked,
        }

        if slot in booked:
            booked_slots_list.append(slot_info)
            available_slots.append(slot_info)
        else:
            available_slots.append(slot_info)

    return {
        "date": date,
        "available_slots": available_slots,
    }


def book_appointment(
    appointment_type: str,
    date: str,
    start_time: str,
    patient_name: str,
    patient_email: str,
    patient_phone: str,
    reason: Optional[str] = None,
) -> Dict:
    """POST /api/calendly/book - Confirm a booking"""

    # Validate all required fields
    required_fields = {
        "appointment_type": appointment_type,
        "date": date,
        "start_time": start_time,
        "patient_name": patient_name,
        "patient_email": patient_email,
        "patient_phone": patient_phone,
    }

    missing_fields = [k for k, v in required_fields.items() if not v]
    if missing_fields:
        return {
            "status": "error",
            "message": f"Missing required fields: {', '.join(missing_fields)}",
            "code": "MISSING_FIELDS",
        }

    # Validate appointment type
    if appointment_type not in APPOINTMENT_TYPES:
        return {
            "status": "error",
            "message": f"Invalid appointment type. Supported: {', '.join(APPOINTMENT_TYPES.keys())}",
            "code": "INVALID_APPOINTMENT_TYPE",
        }

    # Validate date format
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return {
            "status": "error",
            "message": "Invalid date format. Use YYYY-MM-DD",
            "code": "INVALID_DATE_FORMAT",
        }

    # Validate time format
    try:
        datetime.strptime(start_time, "%H:%M")
    except ValueError:
        return {
            "status": "error",
            "message": "Invalid time format. Use HH:MM",
            "code": "INVALID_TIME_FORMAT",
        }

    # Check if slot is available
    booked = BOOKED_SLOTS.get(date, {}).get(appointment_type, [])
    if start_time in booked:
        return {
            "status": "error",
            "message": f"Time slot {start_time} on {date} is already booked",
            "code": "SLOT_NOT_AVAILABLE",
        }

    # Validate email format
    if "@" not in patient_email or "." not in patient_email:
        return {
            "status": "error",
            "message": "Invalid email format",
            "code": "INVALID_EMAIL",
        }

    # Validate phone format (basic check)
    if len(patient_phone.replace("-", "").replace(" ", "").replace("+", "")) < 10:
        return {
            "status": "error",
            "message": "Invalid phone format",
            "code": "INVALID_PHONE",
        }

    # Create booking
    duration = APPOINTMENT_TYPES[appointment_type]["duration_minutes"]
    end_time = calculate_end_time(start_time, duration)
    booking_id = f"APPT-{datetime.now().strftime('%Y')}-{str(uuid.uuid4())[:8].upper()}"
    confirmation_code = str(uuid.uuid4())[:6].upper()

    booking = {
        "booking_id": booking_id,
        "status": "confirmed",
        "confirmation_code": confirmation_code,
        "details": {
            "appointment": {
                "type": appointment_type,
                "name": APPOINTMENT_TYPES[appointment_type]["name"],
                "duration": duration,
                "date": date,
                "start_time": start_time,
                "end_time": end_time,
            },
            "patient": {
                "name": patient_name,
                "email": patient_email,
                "phone": patient_phone,
            },
            "reason": reason or "General appointment",
            "booking_timestamp": datetime.now().isoformat(),
            "confirmation_sent": True,
            "confirmation_email": patient_email,
        },
    }

    # Add to booked slots
    if date not in BOOKED_SLOTS:
        BOOKED_SLOTS[date] = {}
    if appointment_type not in BOOKED_SLOTS[date]:
        BOOKED_SLOTS[date][appointment_type] = []

    BOOKED_SLOTS[date][appointment_type].append(start_time)
    BOOKINGS_DB.append(booking)

    logger.info(f"Booking created: {booking_id}")

    return booking
