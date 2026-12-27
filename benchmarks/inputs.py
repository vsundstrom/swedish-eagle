"""Prepare benchmark images from local copies of the original datasets."""

import csv
import hashlib
import io
import re
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def norm(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def join_page(lines):
    # This test preserves repeated spaces within a line.
    parts = (
        re.sub(r"\s", " ", unicodedata.normalize("NFC", text or "")).strip()
        for text in lines
    )
    return " ".join(filter(None, parts))


def lines(root, hurricane):
    import pyarrow.parquet as pq

    files = sorted(root.glob("*_eval_lines_*.parquet"))
    if len(files) != 19:
        raise ValueError(f"Expected 19 Parquet files in {root}, found {len(files)}")
    for path in files:
        volume = path.name.split("_eval_")[0]
        for batch in pq.ParquetFile(path).iter_batches(batch_size=16):
            for row in batch.to_pylist():
                with Image.open(io.BytesIO(row["image"]["bytes"])) as raw:
                    rgb = raw.convert("RGB")
                if hurricane:
                    image = rgb.resize((1024, 192), Image.Resampling.BILINEAR)
                else:
                    width = max(1, int(rgb.width * 96 / rgb.height))
                    image = rgb.resize((width, 96), Image.Resampling.LANCZOS)
                yield volume, norm(row["transcription"]), np.array(image)


def points(line, tag):
    node = line.find(f"./{{*}}{tag}")
    result = []
    for pair in node.get("points", "").split() if node is not None else ():
        xy = tuple(round(float(c)) for c in pair.split(","))
        if not result or xy != result[-1]:
            result.append(xy)
    return result


def polygon(image, line):
    h, w = image.shape[:2]
    pts = np.array(points(line, "Coords"), dtype=np.int32)
    pts[:] = np.clip(pts, 0, (w - 1, h - 1))
    x, y, cw, ch = cv2.boundingRect(pts)
    crop = image[y : y + ch, x : x + cw].copy()
    mask = cv2.fillPoly(np.zeros((ch, cw), np.uint8), [pts - (x, y)], 255)
    crop[mask == 0] = 255
    scaled = Image.fromarray(crop).resize((1024, 192), Image.Resampling.BILINEAR)
    # Match the JPEG intermediate used for this panel.
    ok, buf = cv2.imencode(".jpg", np.asarray(scaled), [cv2.IMWRITE_JPEG_QUALITY, 93])
    if not ok:
        raise ValueError("Could not encode line")
    return cv2.cvtColor(cv2.imdecode(buf, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)


def spacing(lines, height, width):
    """Estimate row spacing from neighbouring, horizontally overlapping baselines."""
    traces = []
    for line in lines:
        xy = np.array(points(line, "Baseline"), np.float32).reshape(-1, 2)
        xy = xy[np.argsort(xy[:, 0])]
        traces.append(xy[np.r_[True, np.diff(xy[:, 0]) > 0]] if len(xy) else xy)
    left, right, y = np.array(
        [
            (p[0, 0], p[-1, 0], np.median(p[:, 1])) if len(p) >= 2 else (0, 0, 0)
            for p in traces
        ],
        np.float32,
    ).T
    widths = right - left
    overlap = np.minimum.outer(right, right) - np.maximum.outer(left, left)
    gap = np.abs(y[:, None] - y)
    valid = (overlap >= 0.23 * np.minimum.outer(widths, widths)) & (
        gap > 0.0065 * height
    )
    nearest = np.where(valid, gap, height).min(axis=1)
    keep = (nearest < height * 0.075) & (widths > width * 0.085)
    ref = np.median(nearest[keep]) if keep.sum() >= 4 else height / 36
    nearest = np.where(nearest > ref * 1.65, ref, nearest)
    pitch = np.clip(0.15 * ref + 0.85 * nearest, 0.55 * ref, 1.65 * ref)
    return traces, pitch


def vertical_line(path, line):
    # The single vertical baseline in the test split needs polygon rectification.
    from kraken.lib.segmentation import extract_polygons

    row = SimpleNamespace(
        boundary=points(line, "Coords"), baseline=points(line, "Baseline")
    )
    with Image.open(path) as image:
        crop, _ = next(
            extract_polygons(image, SimpleNamespace(type="baselines", lines=[row]))
        )
        size = (max(1, int(crop.width * 96 / crop.height)), 96)
        return np.array(crop.resize(size, Image.Resampling.LANCZOS).convert("RGB"))


def straighten(image, trace, pitch):
    pitch = max(4.0, float(pitch))
    margin = 0.064 * pitch
    a, b = trace[0, 0], trace[-1, 0]
    width = max(3, round(96 * (b - a + margin * 2) / (pitch * (0.91 + 0.44))))
    x = np.linspace(a - margin, b + margin, width, dtype=np.float32)
    y = np.interp(x, trace[:, 0], trace[:, 1]).astype(np.float32)
    grid = y + np.linspace(-0.91, 0.44, 96, dtype=np.float32)[:, None] * pitch
    patch = cv2.remap(
        image,
        np.broadcast_to(x, grid.shape).copy(),
        grid,
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE,
    )
    return cv2.cvtColor(patch, cv2.COLOR_GRAY2RGB)


def page_lines(path):
    page = ET.parse(path).find(".//{*}Page")
    return page.findall(".//{*}TextLine")


def reference(line):
    return line.findtext("./{*}TextEquiv/{*}Unicode") or ""


def finland(root, hurricane):
    names = sorted((root / "test_pgs.lst").read_text(encoding="utf-8").splitlines())
    if len(set(names)) != 200 or len(names) != 200:
        raise ValueError("Expected 200 distinct test pages")
    for name in names:
        if Path(name).name != name or not name:
            raise ValueError("Invalid page stem")
        path = root / (name + ".jpg")
        image = cv2.imread(
            str(path), cv2.IMREAD_COLOR if hurricane else cv2.IMREAD_GRAYSCALE
        )
        if image is None:
            raise FileNotFoundError(path)
        rows = page_lines(root / (name + ".xml"))
        if not hurricane:
            traces, pitches = spacing(rows, *image.shape)
        for i, line in enumerate(rows):
            text = norm(reference(line))
            if not text:
                continue
            if hurricane:
                crop = polygon(image, line)
            elif len(traces[i]) < 2:
                crop = vertical_line(path, line)
            else:
                crop = straighten(image, traces[i], pitches[i])
            yield name.rsplit("_", 1)[0], text, crop


def pages(root, size):
    from swedish_eagle.document import frames

    paths = {}
    for path in root.rglob("*"):
        match = re.search(r"([A-Z]\d{7}_\d+)$", path.stem)
        ext = path.suffix.lower()
        if not match or ext not in (
            ".image",
            ".jpg",
            ".jpeg",
            ".png",
            ".tif",
            ".tiff",
            ".xml",
        ):
            continue
        key = (match[1], "xml" if ext == ".xml" else "image")
        if key in paths:
            raise ValueError(f"Duplicate input for {key}")
        paths[key] = path

    with (HERE / "page_counts.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["in_" + size] != "1":
                continue
            name = row["page"]
            for kind in ("image", "xml"):
                path = paths[name, kind]
                if (
                    hashlib.sha256(path.read_bytes()).hexdigest()
                    != row[kind + "_sha256"]
                ):
                    raise ValueError(f"Source file differs from the benchmark: {path}")
            [(_, _, frame, _)] = frames(paths[name, "image"], color=True)
            text = join_page(map(reference, page_lines(paths[name, "xml"])))
            if len(text) != int(row["characters"]):
                raise ValueError(f"Reference changed for {name}")
            yield row["volume"], text, frame
