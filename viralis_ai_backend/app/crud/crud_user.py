from typing import Any, Dict, Optional, Union

from sqlalchemy.orm import Session
from passlib.context import CryptContext

# Import the User model and the schemas for creating/updating users.
from viralis_ai_backend.app.db.models.user import User
from viralis_ai_backend.app.schemas.user import UserCreate, UserUpdate

# We use the same password hashing context defined in our security settings.
from viralis_ai_backend.app.core.security import pwd_context

def get_user_by_email(db: Session, *, email: str) -> Optional[User]:
    """
    Fetches a single user from the database by their email address.

    Args:
        db (Session): The SQLAlchemy database session.
        email (str): The email address of the user to retrieve.

    Returns:
        Optional[User]: The User object if found, otherwise None.
    """
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, *, user_in: UserCreate) -> User:
    """
    Creates a new user in the database.

    This function takes the user's details (email and password) from the
    UserCreate schema, hashes the password, and creates a new User record.

    Args:
        db (Session): The SQLAlchemy database session.
        user_in (UserCreate): The Pydantic schema containing the new user's data.

    Returns:
        User: The newly created User object.
    """
    # Create a dictionary of the user data from the input schema.
    # We explicitly exclude the password so we can handle it separately.
    user_data = user_in.model_dump(exclude={"password"})
    
    # Hash the provided password before storing it.
    hashed_password = pwd_context.hash(user_in.password)
    
    # Create a new User model instance.
    db_user = User(**user_data, hashed_password=hashed_password)
    
    # Add the new user to the database session.
    db.add(db_user)
    # Commit the changes to persist the user in the database.
    db.commit()
    # Refresh the object to get the ID and other database-generated values.
    db.refresh(db_user)
    
    return db_user


def update_user(
    db: Session, *, db_user: User, user_in: Union[UserUpdate, Dict[str, Any]]
) -> User:
    """
    Updates an existing user's record in the database.

    This function can handle updates from a Pydantic schema or a raw dictionary.
    It iterates over the provided fields and updates the User object accordingly.
    This is now updated to handle the new Stripe-related fields.

    Args:
        db (Session): The SQLAlchemy database session.
        db_user (User): The existing User object to be updated.
        user_in (Union[UserUpdate, Dict[str, Any]]): The data to update the user with.

    Returns:
        User: The updated User object.
    """
    # If the input is a Pydantic model, convert it to a dictionary.
    if isinstance(user_in, dict):
        update_data = user_in
    else:
        # Exclude unset fields so we don't accidentally nullify existing values.
        update_data = user_in.model_dump(exclude_unset=True)

    # If a new password is provided, hash it before updating.
    if "password" in update_data:
        hashed_password = pwd_context.hash(update_data["password"])
        del update_data["password"] # Remove plain password from update dict
        update_data["hashed_password"] = hashed_password

    # Iterate over the fields in the existing user object and update them
    # with the new values from the update_data dictionary.
    for field in vars(db_user):
        if field in update_data:
            setattr(db_user, field, update_data[field])

    # Add the updated user object to the session and commit the changes.
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user
