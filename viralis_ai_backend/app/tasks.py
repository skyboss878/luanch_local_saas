import replicate
from viralis_ai_backend.app.worker import celery_app
from viralis_ai_backend.app.core.config import settings
from viralis_ai_backend.app.db.session import SessionLocal
from viralis_ai_backend.app.crud import crud_ai_task
from viralis_ai_backend.app.core.email import send_email, generate_password_reset_html
from pydantic import EmailStr
from typing import List

# This file defines the functions that will be run in the background by a Celery worker.
# These tasks are designed to handle long-running operations like API calls or email sending,
# preventing them from blocking the main web server.

@celery_app.task
def generate_ai_content_task(task_id: int, prompt: str):
    """
    A Celery task to generate content using the Replicate AI service.
    This task is executed in the background, allowing the API to respond instantly.
    """
    try:
        # Create a new, independent database session for this background task.
        # This is crucial as tasks run in separate processes.
        db = SessionLocal()

        # Initialize the Replicate client.
        client = replicate.Client(api_token=settings.REPLICATE_API_TOKEN)
        
        # The specific AI model to use from Replicate's library.
        model_identifier = "meta/meta-llama-3-8b-instruct"
        
        # Run the AI model with the user's prompt.
        output = client.run(model_identifier, input={"prompt": prompt})
        
        # The result from the model is often an iterator, so we join the parts.
        full_result = "".join(list(output))

        # Find the task record in the database.
        task = crud_ai_task.get(db, id=task_id)
        if task:
            # Update the task record with the generated result and mark it as 'completed'.
            update_data = {"result": full_result, "status": "completed"}
            crud_ai_task.update(db, db_obj=task, obj_in=update_data)
    
    except Exception as e:
        # If the task fails, update its status to 'failed' for debugging.
        db = SessionLocal()
        task = crud_ai_task.get(db, id=task_id)
        if task:
            update_data = {"status": "failed", "result": str(e)}
            crud_ai_task.update(db, db_obj=task, obj_in=update_data)
    finally:
        # Always close the database session.
        db.close()


@celery_app.task
def send_password_reset_email_task(email: List[EmailStr], token: str):
    """
    A Celery task to send a password reset email.
    Sending emails can sometimes be slow due to network latency with the mail server.
    Running it in the background ensures the user gets an immediate API response.
    """
    try:
        html_content = generate_password_reset_html(token=token)
        # The `send_email` function is async, so we need to run it within an event loop.
        # Celery's eventlet/gevent workers handle this automatically.
        # Note: A more complex setup might require `asyncio.run()`.
        import asyncio
        asyncio.run(send_email(
            email=email,
            subject="Luanch Local - Password Reset Request",
            html_content=html_content,
        ))
    except Exception as e:
        # Log the error if the email fails to send. In a real production system,
        # you would use a proper logging library and might have a retry mechanism.
        print(f"Failed to send password reset email to {email}: {e}")
