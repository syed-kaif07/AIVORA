from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.deps import get_db, require_role, verify_hospital_scope
from app.models.consent import Consent
from app.models.patient import Patient
from app.models.audit import AuditLog
from app.models.user import User
from app.schemas.consent import (
    ConsentRequestIn,
    ConsentRequestOut,
    ConsentRecordIn,
    ConsentOut
)

router = APIRouter()

CONSENT_PROMPT_TEXT = (
    "This call may be recorded and processed by AI for triage purposes, "
    "as per DPDP Act 2023 and HIPAA. Do you consent? Say yes or no."
)

def get_next_step(consent_given: bool) -> str:
    """Helper stub to determine the next step in the pipeline.
    
    Log it with a print statement for now.
    """
    next_step = "voice_pipeline" if consent_given else "human_handoff"
    print(f"STUB LOG: Consent status is {consent_given}. Next step resolved to: {next_step}")
    return next_step

@router.post("/request", response_model=ConsentRequestOut)
def request_consent(
    request_data: ConsentRequestIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["api_service", "admin", "chief_physician", "doctor"]))
):
    """Retrieve DPDP/HIPAA compliant prompt text for consent capture and log request to audit."""
    # Retrieve patient and verify multi-tenant hospital scope
    patient = db.query(Patient).filter(Patient.id == request_data.patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    verify_hospital_scope(patient.hospital_id, current_user)
    
    # Write audit log entry
    audit_log = AuditLog(
        actor_id=current_user.id,
        action="consent_requested",
        entity="consent",
        entity_id=None,
        details={
            "patient_id": str(request_data.patient_id),
            "call_id": request_data.call_id
        }
    )
    db.add(audit_log)
    db.commit()
    
    return ConsentRequestOut(
        prompt_text=CONSENT_PROMPT_TEXT,
        call_id=request_data.call_id
    )

@router.post("/record", response_model=ConsentOut)
def record_consent(
    record_data: ConsentRecordIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["api_service", "admin", "chief_physician", "doctor"]))
):
    """Record patient's consent decision (upsert logic), log to audit, and output next step."""
    # Retrieve patient and verify multi-tenant hospital scope
    patient = db.query(Patient).filter(Patient.id == record_data.patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    verify_hospital_scope(patient.hospital_id, current_user)
    
    # Check if a consent record already exists for this combination
    consent = db.query(Consent).filter(
        Consent.patient_id == record_data.patient_id,
        Consent.call_id == record_data.call_id,
        Consent.consent_type == record_data.consent_type
    ).first()
    
    if consent:
        # Update existing record
        consent.consent_given = record_data.consent_given
    else:
        # Create new record
        consent = Consent(
            patient_id=record_data.patient_id,
            call_id=record_data.call_id,
            consent_given=record_data.consent_given,
            consent_type=record_data.consent_type
        )
        db.add(consent)
        
    db.flush()  # Populate consent.id if created
    
    # Resolve the next step and print log
    next_step = get_next_step(record_data.consent_given)
    
    # Write audit log entry
    action_type = "consent_granted" if record_data.consent_given else "consent_denied"
    audit_log = AuditLog(
        actor_id=current_user.id,
        action=action_type,
        entity="consent",
        entity_id=consent.id,
        details={
            "patient_id": str(record_data.patient_id),
            "call_id": record_data.call_id,
            "consent_given": record_data.consent_given,
            "consent_type": record_data.consent_type,
            "resolved_next_step": next_step
        }
    )
    db.add(audit_log)
    db.commit()
    db.refresh(consent)
    
    return consent
