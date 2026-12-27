"""Catch transcription errors when copying benchmark results into the guide."""

import unittest
from contextlib import redirect_stdout
from io import StringIO

import scores


def table(title):
    section = (scores.HERE / "README.md").read_text(encoding="utf-8").split(title, 1)[1]
    result = {}
    for line in section.split("\n#", 1)[0].splitlines():
        if line.startswith("| "):
            key, *values = [
                cell.strip().replace("**", "") for cell in line.strip("|").split("|")
            ]
            result[key] = values
    return result


class PublishedResults(unittest.TestCase):
    def test_swedish_lines(self):
        rows = table("## Handwritten lines")
        counts = scores.line_scores("lines.csv", (10, 19, 6358, 240791))
        for model in (*scores.READERS, "Apex"):
            chars, errors, exact = counts[model]
            self.assertEqual(
                rows[model][1:], [f"{100 * errors / chars:.2f}%", f"{exact:,}"]
            )
        lions = table("### Swedish Lion baselines")
        for size in ("Large", "Medium", "Small"):
            modes = ("direct", "reread" if size == "Large" else "matched")
            for i, mode in enumerate(modes, 1):
                chars, errors, _ = counts[f"Lion {size} ({mode})"]
                self.assertEqual(lions[size][i], f"{100 * errors / chars:.2f}%")

    def test_finland(self):
        rows = table("## Finnish court records")
        counts = scores.line_scores("finland.csv", (6, 25, 13344, 463400))
        for model, (chars, errors, _) in counts.items():
            self.assertEqual(
                rows[model.split(" (")[0]],
                [f"{errors:,}", f"{100 * errors / chars:.2f}%"],
            )

    def test_pages(self):
        rows = table("## Full pages")
        with redirect_stdout(StringIO()):
            groups = scores.page_scores()
        self.assertEqual(sum(l - e for _, l, e in groups), 1490)
        self.assertEqual(sum(l > e for _, l, e in groups), 8)
        for row in scores.read_counts("pages.csv"):
            column = 0 if row["pages"] == "200" else 1
            rate = 100 * int(row["errors"]) / int(row["characters"])
            self.assertEqual(rows[row["model"].split(" (")[0]][column], f"{rate:.2f}%")

    def test_speed(self):
        rows = table("## Throughput")
        rates = {
            r["model"]: int(r["lines"]) / float(r["read_seconds"])
            for r in scores.read_counts("throughput.csv")
            if r["dataset"] == "lines"
        }
        for name in scores.READERS:
            self.assertEqual(
                rows[name],
                [f"{rates[name]:.1f}", f"{rates[name] / rates['Hurricane']:.1f}×"],
            )


if __name__ == "__main__":
    unittest.main()
