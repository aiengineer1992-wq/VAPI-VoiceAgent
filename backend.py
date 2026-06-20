\"\"\"Real Estate Appointment Management API

This FastAPI backend serves appointment management endpoints that are called from:
- VAPI Voice Agent Dashboard (primary caller)
- Streamlit test dashboard (for testing)

Endpoints support CRUD operations for real estate property viewing appointments.
\"\"\"\n\nfrom database import get_db, init_db, Appointment
init_db()  # Ensure the database and tables are created when the module is imported

import datetime as dt
from pydantic import BaseModel

# ============================================================================
# PYDANTIC DATA CONTRACTS - Request/Response validation schemas
# ============================================================================

class AppointmentRequest(BaseModel):
    \"\"\"Schema for scheduling a new appointment
    
    Args:
        buyer_name: Name of the prospective buyer
        property_type: Type of property (e.g., 'house', 'apartment', 'condo', etc.)
        appointment_time: ISO format datetime when the appointment is scheduled
    \"\"\"
    buyer_name: str
    property_type: str | None
    appointment_time: dt.datetime


class AppointmentResponse(BaseModel):
    \"\"\"Schema for appointment data returned from the API
    
    Args:
        id: Unique appointment identifier in the database
        buyer_name: Name of the prospective buyer
        property_type: Type of property being viewed
        appointment_time: When the appointment is scheduled (ISO format)
        canceled: Whether the appointment has been canceled
        created_at: When the appointment was created in the system
    \"\"\"
    id: int
    buyer_name: str
    property_type:  str | None
    appointment_time: dt.datetime
    canceled: bool
    created_at:dt.datetime


class CancelAppointmentRequest(BaseModel):
    buyer_name: str
    date: dt.date


class CancelAppointmentResponse(BaseModel):
    canceled_count: int


from fastapi import FastAPI, HTTPException, Depends, Query
app= FastAPI()
from sqlalchemy.orm import Session
from sqlalchemy import select
#schedule appointment
@app.post("/schedule_appointment/")
def schedule_appointment(request: AppointmentRequest, db:Session = Depends(get_db)):
    #logic to schedule an appointment, write row to appointment database
    new_appointment = Appointment(
        buyer_name=request.buyer_name,
        property_type=request.property_type,
        appointment_time=request.appointment_time,
    )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)
    new_appointment_return_obj=AppointmentResponse(
        id=new_appointment.id,
        buyer_name= new_appointment.buyer_name,
        property_type= new_appointment.property_type,
        appointment_time= new_appointment.appointment_time,
        canceled= new_appointment.canceled,
        created_at= new_appointment.created_at
    )
    return new_appointment_return_obj

#cancel appointment
@app.post("/cancel_appointment/")
def cancel_appointment(request: CancelAppointmentRequest, db:Session = Depends(get_db)):
    #logic to cancel an appointment, update row in appointment database

    start_dt=dt.datetime.combine(request.date, dt.time.min)
    end_dt= start_dt + dt.timedelta(days=1)
    result=db.execute(
        select(Appointment)
        .where(Appointment.buyer_name == request.buyer_name)
        .where(Appointment.appointment_time >= start_dt)
        .where(Appointment.appointment_time < end_dt)
        .where(Appointment.canceled == False)
    )

    appointments=result.scalars().all()
    if not appointments:
        raise HTTPException(status_code=404, detail="No appointment found for the given buyer name and date")
    for appointment in appointments:
        appointment.canceled = True
    db.commit() 
    
    return CancelAppointmentResponse(canceled_count=len(appointments))

#list appointments
@app.post("/list_appointments/")
def list_appointments(date: dt.date = Query(...), db:Session = Depends(get_db)):
    #logic to list appointments, read rows from appointment database
    try:
        start_dt=dt.datetime.combine(date, dt.time.min)
        end_dt= start_dt + dt.timedelta(days=1)
        result=db.execute(select(Appointment)
                  .where(Appointment.canceled == False)
                  .where(Appointment.appointment_time >= start_dt)
                  .where(Appointment.appointment_time < end_dt)
                  .order_by(Appointment.appointment_time.asc()))
        
        appointments = result.scalars().all()
        booked_appointments= []
        for appointment in appointments:
            appointment_obj=AppointmentResponse(
                id=appointment.id,
                buyer_name=appointment.buyer_name,
                property_type=appointment.property_type,
                appointment_time=appointment.appointment_time,
                canceled=appointment.canceled,
                created_at=appointment.created_at
            )
            booked_appointments.append(appointment_obj)
        
        return booked_appointments
    except Exception as e:
        import traceback
        print(f"ERROR in list_appointments: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


import uvicorn
if __name__ == "__main__":
    uvicorn.run("backend:app", host="127.0.0.1", port=4444,reload=True)