import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from samples.models import DataFile, InvalidTransition, Sample, SequencingRun

TEST_STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
        "OPTIONS": {"location": tempfile.mkdtemp()},
    },
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


@override_settings(STORAGES=TEST_STORAGES, CELERY_TASK_ALWAYS_EAGER=True)
class LimsTestCase(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_user("tech"))
        self.sample = Sample.objects.create(
            barcode="GC-001", name="Liver 1", organism="Mus musculus", sample_type="rna"
        )


class SampleTests(LimsTestCase):
    def test_valid_transition(self):
        self.sample.move_to("qc")
        self.sample.refresh_from_db()
        self.assertEqual(self.sample.status, "qc")

    def test_cannot_skip_steps(self):
        with self.assertRaises(InvalidTransition):
            self.sample.move_to("sequenced")


class ViewTests(LimsTestCase):
    def upload(self, name, content):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(
                self.sample.get_absolute_url(), {"file": SimpleUploadedFile(name, content)}
            )

    def test_login_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)

    def test_dashboard_search(self):
        self.assertContains(self.client.get("/?q=gc-0"), "GC-001")
        self.assertNotContains(self.client.get("/?q=other"), "GC-001")

    def test_organism_filter(self):
        Sample.objects.create(
            barcode="GC-900", name="Blood", organism="Homo sapiens", sample_type="dna"
        )
        response = self.client.get("/", {"organism": "Homo sapiens"})
        self.assertContains(response, "GC-900")
        self.assertNotContains(response, "GC-001")

    def test_csv_export_uses_filters(self):
        Sample.objects.create(
            barcode="GC-900", name="=1+1", organism="Homo sapiens", sample_type="dna"
        )
        response = self.client.get(reverse("sample-export"), {"organism": "Homo sapiens"})
        lines = response.content.decode().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[1], "GC-900,'=1+1,Homo sapiens,DNA,,Received,0")

    def test_create_run(self):
        response = self.client.post(reverse("run-create"), {
            "run_id": "RUN-1", "instrument": "NextSeq 2000",
            "run_date": "2026-12-01", "samples": [self.sample.pk],
        }, follow=True)
        self.assertContains(response, "GC-001")
        self.assertEqual(SequencingRun.objects.get().samples.get(), self.sample)
        self.assertContains(self.client.get(reverse("run-list")), "RUN-1")
        self.assertContains(self.client.get(self.sample.get_absolute_url()), "RUN-1")

    def test_upload_is_processed(self):
        self.upload("a.fastq", b"@r1\nGGCC\n+\nIIII\n")
        data_file = DataFile.objects.get()
        self.assertEqual(data_file.state, "done")
        self.assertEqual(data_file.gc_percent, 100.0)

    def test_broken_files_are_marked(self):
        for name in ["a.fastq", "a.fastq.gz"]:
            with self.subTest(name):
                self.upload(name, b"not fastq")
                self.assertEqual(DataFile.objects.first().state, "error")

    def test_wrong_extension_is_rejected(self):
        self.assertContains(self.upload("a.txt", b"x"), "Please upload")
        self.assertFalse(DataFile.objects.exists())


class ApiTests(LimsTestCase):
    def test_anonymous_is_rejected(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/samples/").status_code, 403)

    def test_create_ignores_status(self):
        response = self.client.post("/api/samples/", {
            "barcode": "GC-002", "name": "Liver 2", "organism": "Mus musculus",
            "sample_type": "dna", "status": "sequenced",
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "received")

    def test_move(self):
        url = f"/api/samples/{self.sample.pk}/move/"
        self.assertEqual(self.client.post(url, {"status": "qc"}).json()["status"], "qc")
        self.assertEqual(self.client.post(url, {"status": "received"}).status_code, 400)
