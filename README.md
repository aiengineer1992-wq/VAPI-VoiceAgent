# VAPI Voice Agent - Real Estate Appointment Management System

A FastAPI backend and Streamlit dashboard for managing real estate property viewing appointments. This system is designed to be integrated with the **VAPI Voice Agent** to enable voice-based appointment scheduling, cancellation, and management.

## 🎯 Overview

This project provides three main endpoints for managing real estate appointments:
- **Schedule Appointment**: Book a new property viewing
- **Cancel Appointments**: Cancel existing bookings
- **List Appointments**: View all appointments for a specific date

### Primary Integration: VAPI Voice Agent Dashboard

The API is primarily consumed by the **VAPI Voice Agent Dashboard**, which uses these endpoints to:
- Accept voice commands from prospective buyers
- Schedule property viewing appointments automatically
- Cancel or modify bookings through natural language interactions
- Display available appointments and booking status

### Secondary Interface: Streamlit Dashboard

A test/demo dashboard is provided for manual testing and demonstration purposes.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- `uv` package manager (recommended)
- SQLite3 (included with Python)

### Installation

1. **Clone the repository**
   ```bash
   cd VAPI-VOICE-AGENT
   ```

2. **Install dependencies with uv**
   ```bash
   uv sync
   ```

### Running the System

#### Option 1: Run Both Services Simultaneously

Open two terminals in the project directory:

**Terminal 1 - Start the Backend API**
```bash
uv run python backend.py
```
The API will be available at: `http://127.0.0.1:4444`

**Terminal 2 - Start the Streamlit Dashboard**
```bash
uv run streamlit run dummy_frontend.py
```
The dashboard will be available at: `http://localhost:8501`

#### Option 2: Run with uvicorn

**Backend only:**
```bash
uv run uvicorn backend:app --reload --host 127.0.0.1 --port 4444
```

**Frontend only:**
```bash
uv run streamlit run dummy_frontend.py
```

---

## 📋 API Endpoints

All endpoints are POST requests. The base URL is `http://localhost:4444`

### 1. Schedule an Appointment

**Endpoint:** `POST /schedule_appointment/`

**Called by:** VAPI Voice Agent when a buyer says "Schedule an appointment"

**Request Body:**
```json
{
    "buyer_name": "Waqas Ahmed",
    "property_type": "house",
    "appointment_time": "2026-06-21T14:00:00"
}
```

**Response:**
```json
{
    "id": 1,
    "buyer_name": "Waqas Ahmed",
    "property_type": "house",
    "appointment_time": "2026-06-21T14:00:00",
    "canceled": false,
    "created_at": "2026-06-20T10:30:00"
}
```

**Status Codes:**
- `200 OK`: Appointment scheduled successfully
- `422 Unprocessable Entity`: Invalid request data

---

### 2. Cancel Appointments

**Endpoint:** `POST /cancel_appointment/`

**Called by:** VAPI Voice Agent when a buyer says "Cancel my appointments"

**Request Body:**
```json
{
    "buyer_name": "Waqas Ahmed",
    "date": "2026-06-21"
}
```

**Response:**
```json
{
    "canceled_count": 2
}
```

**Status Codes:**
- `200 OK`: Appointments canceled successfully
- `404 Not Found`: No appointments found for the given buyer and date
- `422 Unprocessable Entity`: Invalid request data

---

### 3. List Appointments

**Endpoint:** `POST /list_appointments/?date=2026-06-21`

**Called by:** VAPI Voice Agent Dashboard to display all bookings

**Query Parameters:**
- `date` (required): The date to query (ISO format: `YYYY-MM-DD`)

**Response:**
```json
[
    {
        "id": 1,
        "buyer_name": "Waqas Ahmed",
        "property_type": "house",
        "appointment_time": "2026-06-21T09:00:00",
        "canceled": false,
        "created_at": "2026-06-20T10:30:00"
    },
    {
        "id": 2,
        "buyer_name": "Waqas Ahmed",
        "property_type": "apartment",
        "appointment_time": "2026-06-21T14:00:00",
        "canceled": false,
        "created_at": "2026-06-20T11:15:00"
    }
]
```

**Status Codes:**
- `200 OK`: Appointments retrieved successfully (empty array if none exist)
- `422 Unprocessable Entity`: Invalid date format

---

## 📁 Project Structure

```
VAPI-VOICE-AGENT/
├── backend.py                  # FastAPI application with all endpoints
├── database.py                 # SQLAlchemy ORM models and database setup
├── dummy_frontend.py          # Streamlit dashboard for testing
├── pyproject.toml             # Project dependencies (uv)
├── realEstate_appointments_db.db  # SQLite database (auto-created)
└── README.md                  # This file
```

### File Descriptions

#### `backend.py`
The main FastAPI application containing:
- Pydantic models for request/response validation
- Three API endpoints for appointment management
- Database session dependency injection
- Error handling with detailed logging

Key sections:
- **PYDANTIC DATA CONTRACTS**: Request/response schemas with documentation
- **ENDPOINT 1**: Schedule New Appointment
- **ENDPOINT 2**: Cancel Appointments
- **ENDPOINT 3**: List Appointments
- **SERVER STARTUP**: Server configuration and startup

#### `database.py`
Database configuration and models:
- SQLite database setup (`realEstate_appointments_db.db`)
- `Appointment` ORM model with fields:
  - `id`: Unique identifier
  - `buyer_name`: Name of prospective buyer
  - `property_type`: Type of property (house, apartment, etc.)
  - `appointment_time`: Scheduled datetime
  - `canceled`: Boolean flag for cancellation
  - `created_at`: When the appointment was created
- Database session management

#### `dummy_frontend.py`
Streamlit test dashboard with three sections:
- **📅 Schedule Appointment**: Form to create new appointments (simulates VAPI input)
- **❌ Cancel Appointments**: Form to cancel bookings by buyer name and date
- **📋 View Appointments**: Display all appointments for a selected date

---

## 🔄 Integration with VAPI Voice Agent

### How It Works

1. **User speaks to VAPI Voice Agent**
   ```
   "I want to schedule an appointment to view a house on June 21st at 2 PM"
   ```

2. **VAPI Voice Agent processes the voice input**
   - Extracts buyer name, property type, date, and time
   - Validates the information

3. **VAPI calls the backend endpoint**
   ```
   POST http://localhost:4444/schedule_appointment/
   {
       "buyer_name": "Waqas Ahmed",
       "property_type": "house",
       "appointment_time": "2026-06-21T14:00:00"
   }
   ```

4. **Backend processes and stores the appointment**
   - Creates a database record
   - Returns appointment details with ID

5. **VAPI confirms to the user**
   ```
   "Great! I've scheduled your house viewing for June 21st at 2 PM."
   ```

### For Cancellations

1. **User speaks**
   ```
   "Cancel my appointments on June 21st"
   ```

2. **VAPI calls the cancel endpoint**
   ```
   POST http://localhost:4444/cancel_appointment/
   {
       "buyer_name": "Waqas Ahmed",
       "date": "2026-06-21"
   }
   ```

3. **Backend cancels and returns count**
   ```
   {
       "canceled_count": 2
   }
   ```

---

## 💾 Database

### Schema

**Appointments Table**
```sql
CREATE TABLE appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    buyer_name VARCHAR NOT NULL,
    property_type VARCHAR,
    appointment_time DATETIME NOT NULL,
    canceled BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

The database automatically creates itself on first run. Located at: `realEstate_appointments_db.db`

---

## 🧪 Testing

### Using the Streamlit Dashboard

1. Start both services as described in "Getting Started"
2. Open http://localhost:8501
3. Fill in appointment details and click "Schedule"
4. View appointments by selecting a date
5. Cancel appointments by providing buyer name and date

### Using cURL (Command Line)

**Schedule an appointment:**
```bash
curl -X POST http://localhost:4444/schedule_appointment/ \
  -H "Content-Type: application/json" \
  -d '{
    "buyer_name": "Waqas Ahmed",
    "property_type": "house",
    "appointment_time": "2026-06-21T14:00:00"
  }'
```

**List appointments:**
```bash
curl -X POST "http://localhost:4444/list_appointments/?date=2026-06-21"
```

**Cancel appointments:**
```bash
curl -X POST http://localhost:4444/cancel_appointment/ \
  -H "Content-Type: application/json" \
  -d '{
    "buyer_name": "Waqas Ahmed",
    "date": "2026-06-21"
  }'
```

### API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:4444/docs
- **ReDoc**: http://localhost:4444/redoc

---

## 🐛 Troubleshooting

### Backend won't start
- Ensure port 4444 is not in use
- Check that all dependencies are installed: `uv sync`
- Verify Python version is 3.9 or higher

### 500 Internal Server Error
- Check the terminal output of the backend for error messages
- Ensure the database file has proper permissions
- Verify the date format is ISO compliant (YYYY-MM-DD)

### Frontend can't connect to backend
- Ensure the backend is running on http://localhost:4444
- Check that the backend URL in the Streamlit dashboard is correct
- Verify no firewall is blocking localhost connections

### Database issues
- Delete `realEstate_appointments_db.db` to reset
- Restart both services to recreate the database

---

## 📝 Code Comments

All code files include detailed comments explaining:
- Purpose of each function and endpoint
- How VAPI calls each endpoint
- Request/response schemas
- Database operations
- Error handling

Look for sections marked with:
```
# ============================================================================
# [Section Name]
# ============================================================================
```

---

## 🤝 Integration Notes for VAPI Developers

When integrating with VAPI Voice Agent:

1. **Set the correct backend URL** in your VAPI configuration:
   ```
   http://localhost:4444
   ```

2. **For multi-server deployments**, update the host/port in `backend.py`:
   ```python
   uvicorn.run("backend:app", host="0.0.0.0", port=5000)
   ```

3. **Parse voice input** to extract:
   - Buyer name
   - Property type
   - Date and time of appointment

4. **Handle API responses** for success/error cases
5. **Provide voice feedback** to users based on API responses

---

## 📄 License

This project is part of the VAPI Voice Agent demonstration system.

---

## 📞 Support

For issues or questions about integration:
1. Check the troubleshooting section above
2. Review the API documentation at http://localhost:4444/docs
3. Examine the inline code comments in each file
4. Check the Streamlit dashboard logs for frontend issues
