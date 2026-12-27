"""Run a Swedish Eagle release on one local benchmark, without saving transcripts."""

import argparse
import csv
import json
import sys
import time
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path

import cv2
import inputs
import torch
from rapidfuzz.distance import Levenshtein

PANELS = {
    "lines": (6358, 240791),
    "finland": (13344, 463400),
    "pages200": (200, 352164),
    "pages96": (96, 170909),
}


def evaluate(samples, model, batch, pages, device):
    def sync():
        if device == "cuda":
            torch.cuda.synchronize()

    totals = defaultdict(Counter)
    elapsed = 0
    warmed = False
    while group := list(islice(samples, 1 if pages else 160)):
        images = [item[2] for item in group]
        if pages:
            result = model.page(images[0])
            texts = [inputs.join_page(line["text"] for line in result["lines"])]
        else:
            if not warmed:
                model.recognize(iter(images[:batch]))
                warmed = True
            sync()
            start = time.perf_counter()
            results = model.recognize(iter(images))
            sync()
            elapsed += time.perf_counter() - start
            texts = [inputs.norm(r["text"]) for r in results]
        for (volume, truth, _), guess in zip(group, texts, strict=True):
            edits = Levenshtein.distance(truth, guess)
            totals[volume].update(
                items=1, characters=len(truth), errors=edits, exact=int(edits == 0)
            )
        count = sum(t["items"] for t in totals.values())
        if count % (10 if pages else 1600) == 0:
            print(f"{count:,} processed", file=sys.stderr, flush=True)
    return totals, elapsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=PANELS)
    parser.add_argument("data", type=Path, help="Local dataset directory")
    parser.add_argument(
        "--package",
        type=Path,
        required=True,
        help="Trusted directory containing read.py",
    )
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument(
        "--limit", type=int, help="Smoke test only. Skip full-panel validation."
    )
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")

    root = args.package.resolve()
    manifest = json.loads((root / "swedish_eagle" / "model.json").read_bytes())
    builds = {"v1-" + name.lower(): name for name in ("Hurricane", "Storm", "Breeze")}
    name = builds[manifest["build"]]
    sys.path.insert(0, str(root))
    from swedish_eagle import Eagle
    from swedish_eagle.verify import verify

    if verify() != manifest:
        raise ValueError("Package verification failed")
    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    pages = args.panel.startswith("pages")
    batch = 8 if pages and name == "Storm" else 16
    model = Eagle(device=args.device, batch_size=batch, threads=1, words=False)
    if pages:
        samples = inputs.pages(args.data, args.panel[5:])
    else:
        loader = inputs.lines if args.panel == "lines" else inputs.finland
        samples = loader(args.data, name == "Hurricane")
    totals, seconds = evaluate(
        islice(samples, args.limit), model, batch, pages, args.device
    )
    stats = sum(totals.values(), Counter())
    if not stats["characters"]:
        raise ValueError("No reference characters")
    if (
        args.limit is None
        and (stats["items"], stats["characters"]) != PANELS[args.panel]
    ):
        raise ValueError(f"Unexpected sample or character count: {stats}")

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "volume",
            "model",
            "pages" if pages else "lines",
            "characters",
            "errors",
            "exact_pages" if pages else "exact_lines",
        ]
    )
    for i, volume in enumerate(sorted(totals), 1):
        t = totals[volume]
        writer.writerow(
            [
                volume if pages else i,
                name,
                t["items"],
                t["characters"],
                t["errors"],
                t["exact"],
            ]
        )
    label = "SMOKE TEST" if args.limit else args.panel
    print(
        f"{label} / {name} / {stats['items']:,} items / "
        f"{stats['errors']:,} errors in {stats['characters']:,} characters / "
        f"CER {100 * stats['errors'] / stats['characters']:.2f}%",
        file=sys.stderr,
    )
    if not pages:
        print(
            f"{seconds:.3f} s / {stats['items'] / seconds:.2f} lines/s", file=sys.stderr
        )


if __name__ == "__main__":
    main()
