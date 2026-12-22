import gzip
from itertools import zip_longest


class FastqError(ValueError):
    pass


def fastq_stats(fileobj, gzipped=False):
    stream = gzip.GzipFile(fileobj=fileobj) if gzipped else fileobj
    lines = (line.rstrip(b"\r\n") for line in stream)

    reads = bases = gc = quality_sum = 0
    for header, seq, plus, quality in zip_longest(*[lines] * 4):
        reads += 1
        if quality is None:
            raise FastqError(f"Record {reads} is incomplete")
        if not header.startswith(b"@") or not plus.startswith(b"+"):
            raise FastqError(f"Record {reads} is not valid FASTQ")
        if len(seq) != len(quality):
            raise FastqError(f"Record {reads}: sequence and quality length differ")
        seq = seq.upper()
        bases += len(seq)
        gc += seq.count(b"G") + seq.count(b"C")
        quality_sum += sum(quality) - 33 * len(quality)

    if bases == 0:
        raise FastqError("File contains no reads")

    return {
        "read_count": reads,
        "gc_percent": round(100 * gc / bases, 2),
        "mean_quality": round(quality_sum / bases, 2),
    }
