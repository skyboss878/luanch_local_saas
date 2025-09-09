from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict

# This file defines the Pydantic models (schemas) for user data.
# Schemas are used for data validation, serialization, and documentation.
# They act as the interface between the API endpoints and the database models.

class UserBase(BaseModel):
    """
    Base schema for user properties.
    Contains fields that are common to all user-related schemas.
    """
    email: EmailStr
    # Stripe fields are optional because a user is not a paying customer by default.
    # They will be populated by the backend after a user subscribes.
    stripe_customer_id: Optional[str] = None
    subscription_id: Optional[str] = None
    subscription_status: Optional[str] = None


class UserCreate(UserBase):
    """
    Schema for creating a new user.
    Inherits email from UserBase and adds the password field, which is required
    only during account creation.
    """
    password: str


class UserUpdate(BaseModel):
    """
    Schema for updating a user. All fields are optional.
    """
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None


class User(UserBase):
    """

    Schema for returning a user from the API.
    This model represents the data that will be sent back to the client.
    It inherits all fields from UserBase and adds database-generated fields
    like `id` and `is_active`. It explicitly excludes the `hashed_password`.
    """
    id: int
    is_active: bool

    # The `model_config` with `from_attributes = True` tells Pydantic to read the data
    # even if it is not a dict, but an ORM model (like our SQLAlchemy User model).
    # This is crucial for mapping database objects to API responses.
    model_config = ConfigDict(from_attributes=True)

