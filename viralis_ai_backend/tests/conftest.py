import pytest
from httpx import AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from viralis_ai_backend.app.main import app
from viralis_ai_backend.app.db.base import Base
from viralis_ai_backend.app.api.deps import get_db

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create all tables before tests run
Base.metadata.create_all(bind=engine)

def override_get_db():
    """
    Dependency override for tests to use the in-memory SQLite database.
    """
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Apply the override to the FastAPI app instance
app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module")
async def client():
    """
    Pytest fixture that provides an async test client for making API requests.
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    # Clean up the database after all tests in the module have run
    Base.metadata.drop_all(bind=engine)
