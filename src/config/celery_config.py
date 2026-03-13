from celery import Celery

from src.config.settings import settings

celery_app = Celery(
    "deribit_tasks",
    broker=settings.celery_settings.connect_url,
    backend=settings.celery_settings.connect_url,
    include=["src.apps.deribit.tasks"],
)

celery_app.config_from_object("src.config.celery_schedule")
