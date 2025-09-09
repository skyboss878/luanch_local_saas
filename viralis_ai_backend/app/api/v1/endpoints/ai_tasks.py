from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from viralis_ai_backend.app import crud, schemas
from viralis_ai_backend.app.api import deps
from viralis_ai_backend.app.db.models.user import User
# Import the new background task we created.
from viralis_ai_backend.app.tasks import generate_ai_content_task

# This file defines the API endpoints for managing and running AI tasks.
# It has been updated to use Celery for background processing.

router = APIRouter()

@router.post("/run", response_model=schemas.AITask, status_code=status.HTTP_202_ACCEPTED)
def run_ai_task(
    *,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
    task_in: schemas.AITaskCreate
) -> schemas.AITask:
    """
    Submits an AI generation task to be run in the background.

    This endpoint no longer waits for the AI model to complete. Instead, it:
    1. Checks if the user has an active subscription to use the feature.
    2. Creates a new AITask record in the database with a 'pending' status.
    3. Dispatches the actual AI processing to a background Celery worker.
    4. Immediately returns the created task object to the client.
    """
    # In a real application, you would check the user's subscription status here.
    if current_user.subscription_status != 'active':
         raise HTTPException(
             status_code=403,
             detail="You must have an active subscription to run AI tasks."
         )

    # 1. Create the task record in the database.
    # The result will be empty for now, and the status is 'pending'.
    ai_task = crud.crud_ai_task.create_with_owner(
        db=db, obj_in=task_in, owner_id=current_user.id
    )

    # 2. Queue the background job using Celery.
    # We call `.delay()` on our task function, passing in the necessary arguments.
    # Celery will pick this up and execute it in a separate worker process.
    generate_ai_content_task.delay(task_id=ai_task.id, prompt=task_in.prompt)

    # 3. Immediately return the initial task record.
    return ai_task

@router.get("/", response_model=List[schemas.AITask])
def read_user_tasks(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
    skip: int = 0,
    limit: int = 100,
) -> List[schemas.AITask]:
    """
    Retrieves the AI task history for the current user.
    The frontend can poll this endpoint to check the status of pending tasks.
    """
    tasks = crud.crud_ai_task.get_multi_by_owner(
        db=db, owner_id=current_user.id, skip=skip, limit=limit
    )
    return tasks

@router.get("/{task_id}", response_model=schemas.AITask)
def read_task_by_id(
    task_id: int,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
) -> schemas.AITask:
    """
    Retrieves a single task by its ID.
    Allows the frontend to get updates for a specific task.
    """
    task = crud.crud_ai_task.get(db=db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this task")
    return task
