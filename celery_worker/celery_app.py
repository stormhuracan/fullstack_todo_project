import os
import sys

from celery import Celery

from app.core.config import settings

current_file = os.path.abspath(__file__)
project_root = os.path.dirname(os.path.dirname(current_file))  # Два уровня вверх
sys.path.insert(0, project_root)

broker_url = settings.celery_broker_url
result_backend = settings.celery_result_backend


celery_app = Celery(
    "app",
    broker=broker_url,
    backend=result_backend,
)

celery_app.conf.update(
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,  # Важно для ETA!
    worker_prefetch_multiplier=1,  # Не брать много задач заранее
    broker_transport_options={
        "visibility_timeout": 3600,  # 1 час
        "fanout_prefix": True,
        "fanout_patterns": True,
    },
)

# автопоиск задач в папке tasks
celery_app.autodiscover_tasks(["celery_worker.tasks"], related_name="todo_tasks")
