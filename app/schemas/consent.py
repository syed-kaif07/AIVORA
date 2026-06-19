from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime

class ConsentRequestIn(BaseModel):
    patient_id: UUID
    call_id: str

class ConsentRequestOut(BaseModel):
    prompt_text: str
    call_id: str

class ConsentRecordIn(BaseModel):
    patient_id: UUID
    call_id: str
    consent_given: bool
    consent_type: str = "voice_recording"

class ConsentOut(BaseModel):
    id: UUID
    patient_id: UUID
    call_id: str
    consent_given: bool
    consent_type: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
