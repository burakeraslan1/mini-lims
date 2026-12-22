from django.contrib import admin

from .models import DataFile, Sample, SequencingRun


@admin.register(Sample)
class SampleAdmin(admin.ModelAdmin):
    list_display = ["barcode", "name", "organism", "sample_type", "status"]
    list_filter = ["status", "sample_type"]
    search_fields = ["barcode", "name"]


@admin.register(SequencingRun)
class SequencingRunAdmin(admin.ModelAdmin):
    list_display = ["run_id", "instrument", "run_date"]
    filter_horizontal = ["samples"]


@admin.register(DataFile)
class DataFileAdmin(admin.ModelAdmin):
    list_display = ["file", "sample", "state", "read_count"]
