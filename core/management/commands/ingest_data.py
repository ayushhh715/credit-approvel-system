from django.core.management.base import BaseCommand
from core.tasks import ingest_data_task

class Command(BaseCommand):
    help = 'Triggers the ingestion of customer and loan data from Excel files via Celery'

    def handle(self, *args, **kwargs):
        self.stdout.write("Queueing ingestion task...")
        ingest_data_task.delay()
        self.stdout.write(self.style.SUCCESS("Ingestion task queued successfully."))
