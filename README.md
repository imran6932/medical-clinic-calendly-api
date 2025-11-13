# 🏥 Medical Clinic Calendly Integration API

A **FastAPI-based mock Calendly integration** for medical clinic appointment scheduling.  
This API helps fetch appointment availability and book appointments with patient details.

---

## 🚀 Features

- Check available appointment slots by date and appointment type  
- Book appointments with patient information  
- In-memory mock database  
- Detailed Swagger documentation  
- Multiple appointment types with custom durations  
- Clean separation of logic (routes, schemas, services)

---

## 🧱 Project Structure

```
backend/
├── api/
│   └── calendly_integration.py
├── models/
│   └── schemas.py
├── main.py
└── .env
```

---

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/imran6932/medical-clinic-calendly-api.git
cd medical-clinic-calendly-api
```

### 2. Create Virtual Environment
```bash
py -3.12 -m venv .venv
source venv/bin/activate     # macOS / Linux
venv\Scripts\activate      # Windows
```

### 3. Install Requirements
```bash
pip install -r requirements.txt
```

### 4. Run the Server
```bash
python -m backend.main
```

or:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port=8000 --reload
```

---

## 🌍 API Documentation

- **Swagger UI:** http://localhost:8000/docs  
- **ReDoc:** http://localhost:8000/redoc  

---

## 📅 API Endpoints

### GET /api/calendly/availability

Returns available appointment slots for a given date and appointment type.

#### Query Parameters

| Name | Type | Required | Example |
|------|------|----------|---------|
| date | string | Yes | 2025-11-13 |
| appointment_type | string | Yes | consultation |

#### Example Response
```json
{
  "date": "2025-11-13",
  "available_slots": [
    { "start_time": "09:00", "end_time": "09:30", "available": true },
    { "start_time": "09:30", "end_time": "10:00", "available": false }
  ]
}
```

---

### POST /api/calendly/book

Books an appointment for a patient.

#### Example Request Body
```json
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
```

#### Example Response
```json
{
  "booking_id": "APPT-2025-ABC123",
  "status": "confirmed",
  "confirmation_code": "ABC123",
  "details": {
    "appointment": {
      "type": "consultation",
      "name": "General Consultation",
      "duration": 30,
      "date": "2025-11-13",
      "start_time": "10:00",
      "end_time": "10:30"
    },
    "patient": {
      "name": "John Doe",
      "email": "john@example.com",
      "phone": "+1-555-0100"
    },
    "reason": "Annual checkup",
    "booking_timestamp": "2025-11-13T09:30:00Z",
    "confirmation_sent": true,
    "confirmation_email": "john@example.com"
  }
}
```

---

## 📚 Appointment Types

| Type | Description | Duration |
|------|-------------|----------|
| consultation | General Consultation | 30 min |
| followup | Follow-up Visit | 15 min |
| physical | Physical Examination | 45 min |
| special | Specialist Consultation | 60 min |

---

## 🧩 Curl Commands

### Fetch Availability
```bash
curl "http://localhost:8000/api/calendly/availability?date=2025-11-13&appointment_type=consultation"
```

### Book Appointment
```bash
curl -X POST "http://localhost:8000/api/calendly/book" -H "Content-Type: application/json" -d '{
  "appointment_type": "consultation",
  "date": "2025-11-13",
  "start_time": "10:00",
  "patient": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1-555-0100"
  },
  "reason": "Checkup"
}'
```

---

## 👨‍💻 Author

**Imran Ansari**  
_Python Backend Developer_

---

## 📄 License

MIT License © 2025 Imran Ansari
