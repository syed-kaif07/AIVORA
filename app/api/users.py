from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.deps import get_db, require_role
from app.core.security import hash_password
from app.models.user import User
from app.schemas.auth import UserCreate, UserOut

router = APIRouter()

@router.post("/", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "chief_physician"]))
):
    """Create a new user (doctor/admin/chief_physician/api_service) scoped to the creating user's hospital_id.
    
    Protected by role: admin or chief_physician.
    """
    # Check if a user with this email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists",
        )
        
    new_user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        role=user_data.role,
        hospital_id=current_user.hospital_id  # Scope to creating user's hospital
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
