from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import DataFile, InvalidTransition, Sample, SequencingRun


class DataFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataFile
        fields = ["id", "file", "state", "read_count", "gc_percent", "mean_quality", "error"]


class SampleSerializer(serializers.ModelSerializer):
    files = DataFileSerializer(many=True, read_only=True)

    class Meta:
        model = Sample
        fields = [
            "id", "barcode", "name", "organism", "sample_type",
            "concentration", "status", "notes", "created_at", "files",
        ]
        read_only_fields = ["status"]


class SequencingRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = SequencingRun
        fields = ["id", "run_id", "instrument", "run_date", "samples"]


class SampleViewSet(viewsets.ModelViewSet):
    queryset = Sample.objects.prefetch_related("files")
    serializer_class = SampleSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.query_params.get("status")
        return queryset.filter(status=status) if status else queryset

    @action(detail=True, methods=["post"])
    def move(self, request, pk=None):
        sample = self.get_object()
        try:
            sample.move_to(request.data.get("status"))
        except InvalidTransition as exc:
            return Response({"detail": str(exc)}, status=400)
        return Response(self.get_serializer(sample).data)


class SequencingRunViewSet(viewsets.ModelViewSet):
    queryset = SequencingRun.objects.prefetch_related("samples")
    serializer_class = SequencingRunSerializer
