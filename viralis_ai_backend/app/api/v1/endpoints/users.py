from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List

from viralis_ai_backend.app import crud, schemas
from viralis_ai_backend.app.api import deps
from viralis_ai_backend.app.db.models.user import User
from viralis_ai_backend.app.core.config import settings
from viralis_ai_backend.app.core.security import create_access_token, get_password_hash, verify_password_reset_token
# Import the new background task for sending emails.
from viralis_ai_backend.app.tasks import send_password_reset_email_task

# This file defines all API endpoints related to user management.
# It has been updated to use Celery for sending password reset emails.

router = APIRouter()

@router.post("/register", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def register_new_user(
    *,
    db: Session = Depends(deps.get_db),
    user_in: schemas.UserCreate
) -> User:
    """
    Handles new user registration.
    """
    user = crud.user.get_user_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists.",
        )
    user = crud.user.create_user(db, obj_in=user_in)
    return user

@router.post("/login/access-token", response_model=schemas.Token)
def login_for_access_token(
    db: Session = Depends(deps.get_db), form_data: schemas.OAuth2PasswordRequestForm = Depends()
) -> dict:
    """
    Handles user login and returns a JWT access token.
    """
    user = crud.user.authenticate(db, email=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/{user_id}", response_model=schemas.User)
def read_user_by_id(
    user_id: int,
    current_user: User = Depends(deps.get_current_active_user),
    db: Session = Depends(deps.get_db),
) -> User:
    """
    Retrieves a user's profile by their ID.
    """
    if user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this resource")
    user = crud.user.get(db, id=user_id)
    return user

@router.post("/password-recovery", status_code=status.HTTP_202_ACCEPTED)
def recover_password(email_data: schemas.EmailSchema, db: Session = Depends(deps.get_db)):
    """
    Handles a password recovery request by dispatching an email to a background worker.
    """
    user = crud.user.get_user_by_email(db, email=email_data.email)
    if not user:
        return {"msg": "If an account with this email exists, a password reset link has been sent."}

    password_reset_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=15)
    )
    
    # Instead of sending the email directly, we queue it as a background task.
    send_password_reset_email_task.delay(
        email=[email_data.email],
        token=password_reset_token
    )

    return {"msg": "If an account with this email exists, a password reset link has been sent."}


@router.post("/reset-password")
def reset_password(body: schemas.PasswordReset, db: Session = Depends(deps.get_db)):
    """
    Resets the user's password using a valid token.
    """
    user_id = verify_password_reset_token(token=body.token)
    if not user_id:
        raise HTTPException(status_code=400, detail="Invalid or expired password reset token")
    
    user = crud.user.get(db, id=int(user_id))
    if not user:
        raise HTTPException(status_code=404, detail="The user with this id does not exist")

    hashed_password = get_password_hash(body.new_password)
    crud.user.update_user(db, db_user=user, user_in={"hashed_password": hashed_password})

    return {"msg": "Password updated successfully"}
