from django.db import models
from django.urls import reverse


class InvalidTransition(Exception):
    pass


class Sample(models.Model):
    class Status(models.TextChoices):
        RECEIVED = "received", "Received"
        QC = "qc", "Quality control"
        LIBRARY_PREP = "library_prep", "Library prep"
        SEQUENCED = "sequenced", "Sequenced"
        FAILED = "failed", "Failed"

    class SampleType(models.TextChoices):
        DNA = "dna", "DNA"
        RNA = "rna", "RNA"

    TRANSITIONS = {
        Status.RECEIVED: [Status.QC, Status.FAILED],
        Status.QC: [Status.LIBRARY_PREP, Status.FAILED],
        Status.LIBRARY_PREP: [Status.SEQUENCED, Status.FAILED],
        Status.SEQUENCED: [],
        Status.FAILED: [Status.RECEIVED],
    }

    barcode = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=100)
    organism = models.CharField(max_length=100)
    sample_type = models.CharField(max_length=8, choices=SampleType.choices)
    concentration = models.DecimalField(
        "concentration (ng/µl)", max_digits=8, decimal_places=2, null=True, blank=True
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.RECEIVED, editable=False
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.barcode} ({self.name})"

    def get_absolute_url(self):
        return reverse("sample-detail", args=[self.pk])

    @property
    def next_statuses(self):
        return self.TRANSITIONS[self.Status(self.status)]

    def move_to(self, new_status):
        if new_status not in self.next_statuses:
            raise InvalidTransition(f"Cannot move from {self.status} to {new_status}")
        self.status = new_status
        self.save(update_fields=["status"])


class SequencingRun(models.Model):
    run_id = models.CharField(max_length=50, unique=True)
    instrument = models.CharField(max_length=100)
    run_date = models.DateField()
    samples = models.ManyToManyField(Sample, related_name="runs", blank=True)

    class Meta:
        ordering = ["-run_date"]

    def __str__(self):
        return self.run_id

    def get_absolute_url(self):
        return reverse("run-detail", args=[self.pk])


class DataFile(models.Model):
    class State(models.TextChoices):
        PENDING = "pending", "Pending"
        DONE = "done", "Done"
        ERROR = "error", "Error"

    sample = models.ForeignKey(Sample, on_delete=models.CASCADE, related_name="files")
    file = models.FileField(upload_to="fastq/%Y/%m/")
    state = models.CharField(
        max_length=8, choices=State.choices, default=State.PENDING, editable=False
    )
    read_count = models.PositiveIntegerField(null=True, editable=False)
    gc_percent = models.FloatField(null=True, editable=False)
    mean_quality = models.FloatField(null=True, editable=False)
    error = models.CharField(max_length=255, blank=True, editable=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.file.name
