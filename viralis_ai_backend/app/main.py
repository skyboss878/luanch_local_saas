from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import the API routers for different parts of our application.
from viralis_ai_backend.app.api.v1.endpoints import users, ai_tasks, payments
from viralis_ai_backend.app.core.config import settings
from viralis_ai_backend.app.db.base import Base
from viralis_ai_backend.app.db.session import engine

# This file is the main entry point for the backend application.

# The following line creates the database tables based on our SQLAlchemy models.
# It's placed here to ensure that when the application starts, it can connect to the
# database and verify that all necessary tables exist.
Base.metadata.create_all(bind=engine)

# Initialize the FastAPI application instance.
app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set up Cross-Origin Resource Sharing (CORS) middleware.
# This is a crucial security feature that controls which frontend domains are
# allowed to make requests to this backend.
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        # The `allow_origins` is a list of strings, where each string is a URL
        # of a frontend that's permitted to access the API.
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],  # Allows all standard HTTP methods (GET, POST, etc.)
        allow_headers=["*"],  # Allows all HTTP headers.
    )

# Include the API routers into the main application.
# Each router handles a specific feature set (e.g., users, AI tasks).
# By including them here, we make their endpoints available under the `/api/v1` prefix.
app.include_router(users.router, prefix=settings.API_V1_STR, tags=["users"])
app.include_router(ai_tasks.router, prefix=settings.API_V1_STR, tags=["ai_tasks"])
# This is the newly added line to include our Stripe payments endpoints.
app.include_router(payments.router, prefix=settings.API_V1_STR, tags=["payments"])

@app.get("/")
def read_root():
    """
    A simple root endpoint to confirm that the API is running.
    When you navigate to the base URL of the backend, you'll see this message.
    """
    return {"message": "Welcome to the Luanch Local LLC API!"}
