from celery import Celery
from viralis_ai_backend.app.core.config import settings

# This file configures and creates the Celery application instance.
# The worker process will be started using this file.

# Initialize the Celery app instance.
# The first argument is the name of the main module, which is our app's root.
# The `broker` is the URL of our message broker (Redis). Celery uses this to
# send and receive messages about tasks that need to be run.
# The `backend` is also Redis. It's used to store the results of the tasks.
celery_app = Celery(
    "viralis_ai_backend",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# This setting tells Celery to automatically discover any files named `tasks.py`
# within our application's modules. This is where we will define the actual
# functions that we want to run in the background.
celery_app.autodiscover_tasks(["viralis_ai_backend.app"])

# Optional: You can configure other Celery settings here.
# For example, setting the timezone.
celery_app.conf.update(
    timezone='UTC',
    enable_utc=True,
)
