from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import relationship

# Base class is imported from a central location to be used by all SQLAlchemy models.
# This allows tools like Alembic (for database migrations) to find all models easily.
from viralis_ai_backend.app.db.base import Base

class User(Base):
    """
    Database model for a user, now including Stripe payment information.

    This SQLAlchemy model maps to the "users" table in the PostgreSQL database.
    It defines the schema for the table, including column names, data types,
    and constraints.

    Attributes:
        id (Integer): The primary key for the user, auto-incrementing.
        email (String): The user's email address. Must be unique.
        hashed_password (String): The user's password, stored in a hashed format for security.
        is_active (Boolean): A flag to activate or deactivate a user's account.

        tasks (relationship): A one-to-many relationship linking a User to all their AITask records.

    Stripe-Specific Attributes:
        stripe_customer_id (String): Stores the unique ID of the customer object in Stripe.
                                     This is the primary link between our User and Stripe's system.
                                     It's nullable because a user can exist before they become a paying customer.
                                     It's indexed and unique for fast lookups.

        subscription_id (String): Stores the unique ID of the user's active subscription in Stripe.
                                  This is used to manage or cancel the subscription. Nullable.

        subscription_status (String): Stores the status of the user's subscription (e.g., 'active', 'canceled', 'past_due').
                                      We check this field to grant or deny access to premium features.
                                      This field is updated automatically by Stripe webhooks. Nullable.
    """
    __tablename__ = "users"

    # Core User Information
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean(), default=True)

    # Relationships
    tasks = relationship("AITask", back_populates="owner", cascade="all, delete-orphan")

    # Stripe Payment Information
    stripe_customer_id = Column(String, unique=True, index=True, nullable=True)
    subscription_id = Column(String, unique=True, index=True, nullable=True)
    subscription_status = Column(String, nullable=True)

