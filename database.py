"""Database Configuration and ORM Models

This module sets up SQLAlchemy ORM for managing real estate appointments.
Uses SQLite for persistence with automatic table creation.

The Appointment model represents a single property viewing appointment that can be:
- Scheduled by the VAPI voice agent
- Canceled by the VAPI voice agent or user
- Queried for reporting and dashboard displays
"""

import datetime as dt
from sqlalchemy import Boolean, Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

# SQLite database file location (created in the project root directory)
DATABASE_URL = "sqlite:///./realEstate_appointments_db.db"

# Create database engine with SQLite
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Allow multi-threaded access
)

# Session factory for database connections
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models
Base = declarative_base()

# ============================================================================
# ORM MODELS
# ============================================================================

class Appointment(Base):
    \"\"\"Real Estate Appointment Model
    
    Represents a scheduled or past property viewing appointment.
    
    Attributes:
        id: Unique identifier (primary key, auto-incremented)
        buyer_name: Name of the prospective buyer scheduling the appointment
        property_type: Type of property (e.g., 'house', 'apartment', 'condo')
        appointment_time: Scheduled datetime for the viewing
        canceled: Boolean flag indicating if the appointment has been canceled
        created_at: Timestamp when the appointment was created in the system
    
    The appointment_time and buyer_name are indexed for faster queries.
    \"\"\"
    
    __tablename__ = "appointments"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Buyer information
    buyer_name = Column(String, index=True)  # Indexed for quick lookups
    
    # Property details
    property_type = Column(String, nullable=True)  # Optional property type
    
    # Appointment timing
    appointment_time = Column(DateTime, index=True)  # Indexed for date queries
    
    # Status tracking
    canceled = Column(Boolean, default=False)  # Default: appointment is active
    
    # Audit trail
    created_at = Column(DateTime, default=dt.datetime.utcnow)  # Auto-set on creation


# ============================================================================
# DATABASE FUNCTIONS
# ============================================================================

def init_db():
    \"\"\"Initialize the database.
    
    Creates all tables defined in the ORM models if they don't exist.
    Called automatically when the backend module is imported.
    
    This is safe to call multiple times - it only creates tables that don't exist.
    \"\"\"
    Base.metadata.create_all(bind=engine)


def get_db():
    \"\"\"Provide a database session for dependency injection.
    
    Used by FastAPI to inject a database session into route handlers.
    Automatically closes the session after the request completes.
    
    Yields:
        Session: SQLAlchemy database session
        
    Example usage in FastAPI:
        @app.post(\"/endpoint/\")
        def my_endpoint(db: Session = Depends(get_db)):
            # Use db to query/modify data
            pass
    \"\"\"
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  # Ensure session is closed even if an error occurs