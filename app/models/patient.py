import uuid
from sqlalchemy import Column, String, ForeignKey, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import Base

class Patient(Base):
    __tablename__ = "patients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id"), nullable=False)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    dob = Column(Date, nullable=True)

    # Relationships
    hospital = relationship("Hospital", back_populates="patients")
    consents = relationship("Consent", back_populates="patient", cascade="all, delete-orphan")
