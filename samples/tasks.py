import zlib

from celery import shared_task

from .fastq import fastq_stats
from .models import DataFile


@shared_task
def process_data_file(data_file_id):
    data_file = DataFile.objects.get(pk=data_file_id)
    try:
        with data_file.file.open("rb") as f:
            stats = fastq_stats(f, gzipped=data_file.file.name.endswith(".gz"))
    except (ValueError, OSError, EOFError, zlib.error) as exc:
        data_file.state = DataFile.State.ERROR
        data_file.error = str(exc)[:255]
    else:
        for field, value in stats.items():
            setattr(data_file, field, value)
        data_file.state = DataFile.State.DONE
        data_file.error = ""
    data_file.save()
