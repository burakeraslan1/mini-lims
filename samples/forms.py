from django import forms

from .models import DataFile, Sample, SequencingRun

FASTQ_EXTENSIONS = (".fastq", ".fq", ".fastq.gz", ".fq.gz")


class SampleForm(forms.ModelForm):
    class Meta:
        model = Sample
        fields = ["barcode", "name", "organism", "sample_type", "concentration", "notes"]


class SequencingRunForm(forms.ModelForm):
    class Meta:
        model = SequencingRun
        fields = ["run_id", "instrument", "run_date", "samples"]
        widgets = {
            "run_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "samples": forms.CheckboxSelectMultiple,
        }


class DataFileForm(forms.ModelForm):
    class Meta:
        model = DataFile
        fields = ["file"]

    def clean_file(self):
        file = self.cleaned_data["file"]
        if not file.name.endswith(FASTQ_EXTENSIONS):
            raise forms.ValidationError("Please upload a .fastq or .fastq.gz file.")
        return file
