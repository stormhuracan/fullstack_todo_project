import sys
import os
from pathlib import Path

# Добавляем корневую директорию проекта в PYTHONPATH
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Теперь импортируем и запускаем Celery
from celery_worker.celery_app import celery_app

if __name__ == "__main__":
    # Запускаем worker
    celery_app.worker_main(argv=[
        'worker',
        '--loglevel=info',
        '--pool=solo',  # Для Windows
        '-E',  # Включаем events для мониторинга
    ])