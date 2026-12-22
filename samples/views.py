import csv

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import DataFileForm, SampleForm, SequencingRunForm
from .models import InvalidTransition, Sample, SequencingRun
from .tasks import process_data_file


def filter_samples(params):
    samples = Sample.objects.annotate(file_count=Count("files"))
    if status := params.get("status"):
        samples = samples.filter(status=status)
    if organism := params.get("organism"):
        samples = samples.filter(organism=organism)
    if query := params.get("q", "").strip():
        samples = samples.filter(Q(barcode__icontains=query) | Q(name__icontains=query))
    return samples


@login_required
def dashboard(request):
    counts = dict(
        Sample.objects.order_by().values_list("status").annotate(total=Count("id"))
    )
    return render(request, "samples/dashboard.html", {
        "samples": filter_samples(request.GET)[:100],
        "summary": [(value, label, counts.get(value, 0)) for value, label in Sample.Status.choices],
        "organisms": Sample.objects.order_by("organism").values_list("organism", flat=True).distinct(),
        "status": request.GET.get("status", ""),
        "organism": request.GET.get("organism", ""),
        "query": request.GET.get("q", ""),
    })


def csv_safe(value):
    return "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value


@login_required
def sample_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="samples.csv"'
    writer = csv.writer(response)
    writer.writerow(["barcode", "name", "organism", "type", "concentration", "status", "files"])
    for sample in filter_samples(request.GET):
        writer.writerow([
            csv_safe(sample.barcode),
            csv_safe(sample.name),
            csv_safe(sample.organism),
            sample.get_sample_type_display(),
            sample.concentration,
            sample.get_status_display(),
            sample.file_count,
        ])
    return response


@login_required
def sample_create(request):
    form = SampleForm(request.POST or None)
    if form.is_valid():
        return redirect(form.save())
    return render(request, "samples/sample_form.html", {"form": form})


@login_required
def sample_detail(request, pk):
    sample = get_object_or_404(Sample, pk=pk)
    form = DataFileForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        data_file = form.save(commit=False)
        data_file.sample = sample
        data_file.save()
        transaction.on_commit(lambda: process_data_file.delay(data_file.pk))
        return redirect(sample)
    return render(request, "samples/sample_detail.html", {"sample": sample, "form": form})


@login_required
@require_POST
def sample_move(request, pk):
    sample = get_object_or_404(Sample, pk=pk)
    try:
        sample.move_to(request.POST.get("status"))
    except InvalidTransition as exc:
        messages.error(request, str(exc))
    return redirect(sample)


@login_required
def run_list(request):
    runs = SequencingRun.objects.annotate(sample_count=Count("samples"))
    return render(request, "samples/run_list.html", {"runs": runs})


@login_required
def run_create(request):
    form = SequencingRunForm(request.POST or None)
    if form.is_valid():
        return redirect(form.save())
    return render(request, "samples/run_form.html", {"form": form})


@login_required
def run_detail(request, pk):
    run = get_object_or_404(SequencingRun, pk=pk)
    return render(request, "samples/run_detail.html", {"run": run})
