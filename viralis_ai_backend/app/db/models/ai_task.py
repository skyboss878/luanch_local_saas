from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from viralis_ai_backend.app.db.base import Base

class AITask(Base):
    """
    Database model for storing AI-generated tasks.
    Each task is linked to a user.
    """
    __tablename__ = "ai_tasks"

    id = Column(Integer, primary_key=True, index=True)
    prompt = Column(Text, nullable=False)
    result = Column(Text, nullable=True) # The output from the AI model
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="tasks")
