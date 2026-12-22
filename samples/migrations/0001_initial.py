import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Sample",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("barcode", models.CharField(max_length=32, unique=True)),
                ("name", models.CharField(max_length=100)),
                ("organism", models.CharField(max_length=100)),
                (
                    "sample_type",
                    models.CharField(
                        choices=[("dna", "DNA"), ("rna", "RNA")], max_length=8
                    ),
                ),
                (
                    "concentration",
                    models.DecimalField(
                        blank=True,
                        decimal_places=2,
                        max_digits=8,
                        null=True,
                        verbose_name="concentration (ng/µl)",
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("received", "Received"),
                            ("qc", "Quality control"),
                            ("library_prep", "Library prep"),
                            ("sequenced", "Sequenced"),
                            ("failed", "Failed"),
                        ],
                        default="received",
                        editable=False,
                        max_length=16,
                    ),
                ),
                ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "ordering": ["-created_at", "-id"],
            },
        ),
        migrations.CreateModel(
            name="DataFile",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("file", models.FileField(upload_to="fastq/%Y/%m/")),
                (
                    "state",
                    models.CharField(
                        choices=[
                            ("pending", "Pending"),
                            ("done", "Done"),
                            ("error", "Error"),
                        ],
                        default="pending",
                        editable=False,
                        max_length=8,
                    ),
                ),
                ("read_count", models.PositiveIntegerField(editable=False, null=True)),
                ("gc_percent", models.FloatField(editable=False, null=True)),
                ("mean_quality", models.FloatField(editable=False, null=True)),
                ("error", models.CharField(blank=True, editable=False, max_length=255)),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                (
                    "sample",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="files",
                        to="samples.sample",
                    ),
                ),
            ],
            options={
                "ordering": ["-uploaded_at"],
            },
        ),
        migrations.CreateModel(
            name="SequencingRun",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("run_id", models.CharField(max_length=50, unique=True)),
                ("instrument", models.CharField(max_length=100)),
                ("run_date", models.DateField()),
                (
                    "samples",
                    models.ManyToManyField(
                        blank=True, related_name="runs", to="samples.sample"
                    ),
                ),
            ],
            options={
                "ordering": ["-run_date"],
            },
        ),
    ]
