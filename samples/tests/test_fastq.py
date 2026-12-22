import gzip
import io

from django.test import SimpleTestCase

from samples.fastq import FastqError, fastq_stats

VALID = b"@r1\nGGCC\n+\nIIII\n@r2\nATAT\n+\n!!!!\n"


class FastqStatsTests(SimpleTestCase):
    def test_stats(self):
        self.assertEqual(
            fastq_stats(io.BytesIO(VALID)),
            {"read_count": 2, "gc_percent": 50.0, "mean_quality": 20.0},
        )

    def test_gzip(self):
        stats = fastq_stats(io.BytesIO(gzip.compress(VALID)), gzipped=True)
        self.assertEqual(stats["read_count"], 2)

    def test_invalid_files(self):
        cases = {
            "empty": b"",
            "incomplete record": b"@r1\nGG\n+\n",
            "bad header": b"r1\nGG\n+\nII\n",
            "length mismatch": b"@r1\nGG\n+\nI\n",
        }
        for name, content in cases.items():
            with self.subTest(name), self.assertRaises(FastqError):
                fastq_stats(io.BytesIO(content))
