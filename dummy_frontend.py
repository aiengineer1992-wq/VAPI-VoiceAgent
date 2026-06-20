"""Real Estate Appointment Management Dashboard

Streamlit dashboard for testing the appointment management API.
This dashboard simulates what the VAPI Voice Agent would call.

Usage:
    uv run streamlit run dummy_frontend.py

Then open http://localhost:8501 in your browser.
"""

import streamlit as st
import datetime as dt
import requests

# Set page title
st.title("REAL ESTATE APPOINTMENTS DASHBOARD")

# Input for backend API URL (configurable during testing)
base_url = st.text_input(
    "Backend URL",
    "http://localhost:4444"
).rstrip("/")  # Remove trailing slash if present

# ============================================================================
# SECTION 1: SCHEDULE APPOINTMENT
# ============================================================================
# This section allows scheduling a new real estate viewing appointment
# Mimics what the VAPI Voice Agent would do when a buyer wants to book a time

st.subheader("📅 Schedule Appointment")

# Input fields for appointment scheduling
buyer_name = st.text_input("Buyer name", placeholder="e.g., Waqas Ahmed")
property_type = st.text_input("Property Type", placeholder="e.g., house, apartment, condo")
start_date = st.date_input(
    "Date",
    value=dt.date.today() + dt.timedelta(days=1)
)
start_time = st.time_input(
    "Time",
    value=dt.time(9, 0)
)

# Schedule button - calls the backend API
if st.button("Schedule", key="schedule_btn"):
    # Combine date and time into datetime
    start_dt = dt.datetime.combine(start_date, start_time)
    
    # Prepare request payload matching the AppointmentRequest schema
    payload = {
        "buyer_name": buyer_name.strip(),
        "property_type": property_type.strip() or None,
        "appointment_time": start_dt.isoformat(),  # ISO format: 2026-06-21T14:00:00
    }
    
    try:
        # Call the backend endpoint
        resp = requests.post(
            f"{base_url}/schedule_appointment/",
            json=payload,
            timeout=10
        )
        resp.raise_for_status()  # Raise exception for HTTP errors
        st.success("✅ Appointment scheduled successfully!")
    except requests.RequestException as exc:
        st.error(f"❌ Schedule failed: {exc}")

st.divider()

# ============================================================================
# SECTION 2: CANCEL APPOINTMENTS
# ============================================================================
# This section allows canceling all appointments for a buyer on a specific date
# Mimics what the VAPI Voice Agent would do when a buyer wants to cancel bookings

st.subheader("❌ Cancel Appointments")

# Input fields for cancellation
cancel_name = st.text_input(
    "Buyer name to cancel",
    key="cancel_name",
    placeholder="e.g., Waqas Ahmed"
)
cancel_date = st.date_input(
    "Date to cancel",
    key="cancel_date",
    value=dt.date.today()
)

# Cancel button - calls the backend API
if st.button("Cancel appointments", key="cancel_btn"):
    # Prepare request payload matching the CancelAppointmentRequest schema
    payload = {
        "buyer_name": cancel_name.strip(),
        "date": cancel_date.isoformat()  # ISO format: 2026-06-21
    }
    
    try:
        # Call the backend endpoint
        resp = requests.post(
            f"{base_url}/cancel_appointment/",
            json=payload,
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json() if resp.content else {}
        canceled_count = data.get('canceled_count', 0)
        st.success(f"✅ Canceled {canceled_count} appointment(s)")
    except requests.HTTPError:
        st.error(f"❌ Error: {resp.text}")
    except requests.RequestException as exc:
        st.error(f"❌ Cancel failed: {exc}")
st.divider()

# ============================================================================
# SECTION 3: LIST APPOINTMENTS
# ============================================================================
# This section displays all appointments for a specific date
# Mimics what the VAPI Voice Agent dashboard would show to view all bookings

st.subheader("📋 View Appointments")

# Input field for date to check
appointments_date = st.date_input(
    "Date to check appointments",
    key="check_appointment_date",
    value=dt.date.today()
)

# View appointments button - calls the backend API
if st.button("Check appointments", key="list_btn"):
    try:
        # Prepare query parameters
        params = {"date": appointments_date.isoformat()}  # ISO format: 2026-06-21
        
        # Call the backend endpoint
        resp = requests.post(
            f"{base_url}/list_appointments/",
            params=params,
            timeout=10
        )
        resp.raise_for_status()
        
        # Get appointments data
        appointments = resp.json()
        
        if appointments:
            # Display appointments in a table format
            st.dataframe(
                appointments,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "id": "ID",
                    "buyer_name": "Buyer Name",
                    "property_type": "Property Type",
                    "appointment_time": "Appointment Time",
                    "canceled": "Canceled",
                    "created_at": "Created At"
                }
            )
        else:
            st.info("No appointments scheduled for this date.")
            
    except requests.RequestException as exc:
        st.warning(f"⚠️ Could not load appointments: {exc}")