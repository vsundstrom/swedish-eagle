"""Verify published counts. Only --bootstrap needs NumPy."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
READERS = ("Hurricane", "Storm", "Breeze")
LION = "Lion Large (earlier Eagle layout)"


def read_counts(filename):
    with (HERE / filename).open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def line_scores(filename, expected):
    volumes = defaultdict(dict)
    for row in read_counts(filename):
        model, volume = row["model"], int(row["volume"])
        if volume in volumes[model]:
            raise ValueError(f"Duplicate volume {volume} for {model}")
        counts = tuple(
            int(row[k]) for k in ("lines", "characters", "errors", "exact_lines")
        )
        n, chars, errors, exact = counts
        if n <= 0 or chars <= 0 or not 0 <= exact <= n or errors < n - exact:
            raise ValueError(f"Invalid counts for {model} in volume {volume}")
        volumes[model][volume] = counts

    if len(volumes) != expected[0] or not set(READERS).issubset(volumes):
        raise ValueError(f"Missing or unexpected models in {filename}")
    reference = None
    results = {}
    for model, records in volumes.items():
        counts = {volume: values[:2] for volume, values in records.items()}
        if reference is None:
            reference = counts
        lines, chars, errors, exact = map(sum, zip(*records.values()))
        if counts != reference or (len(records), lines, chars) != expected[1:]:
            raise ValueError(f"Inconsistent test set for {model}")
        results[model] = (chars, errors, exact)
    return results


def page_scores():
    records = list(read_counts("page_counts.csv"))
    if len(records) != 245 or len({r["page"] for r in records}) != 245:
        raise ValueError("Expected 245 distinct pages")
    if sum(r["in_96"] == r["in_200"] == "1" for r in records) != 51:
        raise ValueError("Unexpected overlap between page tests")
    expected = list(read_counts("pages.csv"))
    totals = {
        (int(r["pages"]), r["model"]): (int(r["characters"]), int(r["errors"]))
        for r in expected
    }
    if len(expected) != 7 or len(totals) != 7:
        raise ValueError("Missing or repeated page totals")
    for size in (200, 96):
        sample = [r for r in records if r[f"in_{size}"] == "1"]
        if len(sample) != size or len({r["volume"] for r in sample}) != 12:
            raise ValueError(f"Incomplete {size}-page panel")
        chars = sum(int(r["characters"]) for r in sample)
        results = {}
        for model in (*READERS, LION) if size == 96 else READERS:
            column = "Lion_Large" if model == LION else model
            errors = sum(int(r[column]) for r in sample)
            if totals[size, model] != (chars, errors):
                raise ValueError(f"Page scores differ for {model} on {size} pages")
            results[model] = (chars, errors, None)
        print(f"\n{size} pages")
        print_scores(results)
    paired = defaultdict(lambda: [0, 0, 0])
    for row in records:
        if row["in_96"] == "1":
            for j, k in enumerate(("characters", "Lion_Large", "Hurricane")):
                paired[row["volume"]][j] += int(row[k])
    return [paired[k] for k in sorted(paired)]


def compare(rows, bootstrap):
    chars, lion, eagle = map(sum, zip(*rows))
    wins = sum(e < l for _, l, e in rows)
    print(
        f"Hurricane vs Lion Large: {lion - eagle:,} fewer errors "
        f"({100 * (lion - eagle) / lion:.1f}%), lower CER in {wins}/{len(rows)} volumes"
    )
    print(f"Difference: {100 * (eagle - lion) / chars:+.2f} percentage points")
    if bootstrap:
        import numpy as np

        rng = np.random.default_rng(998211)
        indices = rng.integers(0, len(rows), size=(20_000, len(rows)))
        c, l, e = np.asarray(rows, dtype=np.int64)[indices].sum(axis=1).T
        lo, hi = np.percentile(100 * (e - l) / c, [2.5, 97.5])
        print(f"Paired 95% interval: {lo:+.2f} to {hi:+.2f} percentage points")


def throughput():
    rates = {}
    for r in read_counts("throughput.csv"):
        key = r["dataset"], r["model"]
        n = int(r["lines"])
        seconds = float(r["read_seconds"])
        if (
            key in rates
            or n != {"lines": 6358, "finland": 13344}[key[0]]
            or not seconds > 0
        ):
            raise ValueError(f"Invalid timing for {key}")
        rates[key] = n / seconds
    for dataset in ("lines", "finland"):
        print(f"\nThroughput / {dataset}")
        for model in READERS:
            rate = rates[dataset, model]
            print(
                f"{model:<16} {rate:6.1f} lines/s   {rate / rates[dataset, 'Hurricane']:.1f}×"
            )


def print_scores(results):
    for model, (chars, errors, exact) in sorted(
        results.items(), key=lambda row: row[1][1]
    ):
        suffix = "" if exact is None else f"   {exact:>5,} exact lines"
        print(
            f"{model:<35} {errors:>7,} / {chars:>7,}   {100 * errors / chars:5.2f}%{suffix}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--bootstrap", action="store_true", help="Compute the paired 95% interval"
    )
    args = parser.parse_args()
    print("6,358 Swedish lines / CER")
    print_scores(line_scores("lines.csv", (10, 19, 6358, 240791)))
    print("\n13,344 Finnish court record lines / CER")
    print_scores(line_scores("finland.csv", (6, 25, 13344, 463400)))
    compare(page_scores(), args.bootstrap)
    throughput()
