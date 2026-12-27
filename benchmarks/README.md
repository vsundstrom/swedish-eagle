# Evaluation

[Overview](../README.md) / [Run a model](#run-a-model) / [Swedish lines](#handwritten-lines) / [Full pages](#full-pages) / [Finnish court records](#finnish-court-records) / [Throughput](#throughput)

Use the [line results](#handwritten-lines) to compare transcription on cropped text. Use the [page results](#full-pages) to include missed lines, layout and reading order. Lower character error rates (CER) are better.

## Check published scores

From the repository root, run the following command with Python 3.10 or later. It uses only the standard library.

```sh
python benchmarks/scores.py
```

The script recalculates character error rates from [Swedish line counts](lines.csv), [full-page totals](pages.csv) and [Finnish court records](finland.csv). It also checks the [individual page counts](page_counts.csv) against the published totals and derives throughput from [measured reading times](throughput.csv).

Run `python benchmarks/test_scores.py` to check the tables in this guide against the CSV files.

<details>
<summary>Scoring rules and confidence interval</summary>

For the 96-page confidence interval, install NumPy and run `python benchmarks/scores.py --bootstrap`. Each of 20,000 draws samples 12 volumes with replacement, keeping the systems paired. The script computes pooled CER for each system, then reports the 2.5th and 97.5th percentiles of Hurricane minus Lion Large. The random seed is 998211.

**Character error rate (CER)** is the sum of character substitutions, insertions and deletions divided by the number of reference characters. Lower is better. The calculation pools counts across volumes, so longer volumes contribute more. All tests preserve case and normalize Unicode to NFC. The line tests collapse runs of whitespace. The page tests replace each whitespace character with a space, trim each line and join nonempty lines with one space. They preserve repeated spaces inside a line. Each line or page is scored independently.

</details>

## Handwritten lines

The [Riksarkivet test set](https://huggingface.co/datasets/Riksarkivet/eval_htr_out_of_domain_lines) contains **6,358 handwritten lines** from 19 volumes, with 240,791 reference characters. Each model reads pre-cropped lines. Earlier experiments on this set informed how Eagle handles long lines, so these results are not a blind evaluation.

[![Swedish Eagle V1 line CER and parameter counts for Apex, Hurricane, Storm and Breeze](../assets/inline/models.png)](../assets/models.png)

| Model | Parameters | CER | Exact lines |
|:---|---:|---:|---:|
| Apex | 505,545,876 | 4.36% | 2,313 |
| Hurricane | 199,492,188 | 4.78% | 2,251 |
| Storm | 34,265,924 | 6.03% | 1,555 |
| Breeze | 6,622,222 | 8.49% | 1,064 |

An exact line matches the reference character for character after normalization. Apex provided training signals for the three released models. Its weights are private. The tables include its saved results for comparison.

### Swedish Lion baselines

The [accuracy plot](../assets/accuracy.png) uses a **linear parameter axis**. Character accuracy equals 100% minus CER. The chart uses the stronger result for each Lion model, shown in the last column.

| Lion reader | Parameters | Direct CER | CER in chart |
|:---|---:|---:|---:|
| Large | 505,971,712 | 5.09% | 4.70% |
| Medium | 15,824,514 | 7.51% | 7.36% |
| Small | 3,204,586 | 9.74% | 9.48% |

- **Large** reads each line once in the direct test. For the chart, both Lion Large and Hurricane could split long lines into overlapping sections and read them again.
- **Medium and Small** use simpler decoding in the direct test. For the chart, we matched Medium to Storm and Small to Breeze. Each pair used the same image scaling and temperature and considered four possible readings.
- **Parameter counts** cover each Eagle package, including page analysis and optional image enhancement. Lion counts cover the line readers alone. The counts for Small and Medium reflect the exported models, where some layers are combined.

Hurricane made 11,519 character errors. Lion Large made 11,324 with rereading and 12,249 in direct mode. The comparison on the [project page](../README.md#swedish-line-recognition) uses the stronger Lion result.

## Full pages

These tests include line detection, reading order and transcription. Reference lines follow the order of the TextLine elements in PAGE XML. The two samples share 51 pages and should be reported separately.

| Reader | 200 pages | 96 pages |
|:---|---:|---:|
| Hurricane | **6.11%** | **5.92%** |
| Storm | 7.19% | 7.06% |
| Breeze | 8.47% | 8.37% |
| Lion Large | — | 6.79% |

The **200-page test** covers 352,164 reference characters from 12 volumes. Selection required at least eight transcribed lines, at most 160 lines and a transcription for every line. Pages were sampled across volumes. All three Eagle readers used their default settings. No Lion Large score is available for this set.

The **96-page comparison** covers 170,909 characters from 12 volumes. Hurricane used its own page analysis. An earlier Eagle layout system supplied line crops to Lion Large. The result compares two complete pipelines.

Hurricane made 10,118 character errors against 11,608 for Lion Large, a **12.8% relative reduction**. Hurricane led in 8 of 12 volumes. The paired 95% interval for the difference in CER across volumes was −2.60 to +0.18 percentage points. It includes zero, so the result does not establish a consistent advantage across collections.

### Detector size

Eagle’s line detector for running text contains 87,209 parameters in the exported ONNX model. The [Riksarkivet YOLO26s checkpoint](https://huggingface.co/Riksarkivet/yolo26s-handwritten-lines-2/blob/main/model.pt) contains 11,434,463. Eagle locates baselines and YOLO26s predicts masks. These counts cover the detectors alone. A comparison of detection accuracy or speed would require a shared evaluation.

## Finnish court records

The [Finnish Court Records dataset](https://zenodo.org/records/4767732) provides a second test of historical Swedish handwriting. This sample covers **13,344 cropped lines** from 25 volumes and 463,400 reference characters.

| Reader | Character errors | CER |
|:---|---:|---:|
| Hurricane | 20,063 | 4.33% |
| Storm | 20,148 | 4.35% |
| Breeze | 27,226 | 5.88% |
| Lion Large | 18,359 | 3.96% |
| Lion Medium | 20,179 | 4.35% |
| Lion Small | 25,862 | 5.58% |

Storm made 31 fewer errors than Lion Medium. Both rates round to 4.35%. One volume accounts for 53.7% of the reference characters, so it has a large influence on the overall scores.

Eagle ran with its default settings. We scored each Lion model’s saved predictions from a single pass. Medium and Small ran at full precision. Storm, Breeze, Medium and Small used straightened crops. Hurricane and Lion Large used a different crop format for the same lines. Because the image preparation and decoding settings differ, compare scores within each test.

## Throughput

| Model | Cropped lines/s | Relative to Hurricane |
|:---|---:|---:|
| Hurricane | 18.8 | 1.0× |
| Storm | 60.1 | 3.2× |
| Breeze | 123.1 | 6.5× |

Measurements use the Swedish line set and a single NVIDIA RTX 2080 Ti. After a 16-line warm-up, each reader processes consecutive blocks of up to 160 lines with a batch size of 16. We waited for GPU work to finish before starting and stopping the timer. Timings exclude image loading and line detection. Full-page throughput depends on scan resolution, layout and line count.

## Evaluation scope

The weights and inference settings were fixed before the final evaluation. Some comparisons, including Apex and Lion Large, use saved predictions scored against the same references. We do not know which documents appeared in every upstream model’s training data.

The commands below run Hurricane, Storm or Breeze on the original images. For Apex and Lion, the repository provides error counts for comparison.

## Run a model

[Install a model package](../RUNNING.md#install-a-model) with Python 3.12. Keep that environment active, return to the repository root and set `MODEL` to the extracted folder containing `read.py`. The examples use Bash.

```sh
MODEL=/path/to/SwedishEagle-V1-Hurricane
python -m pip install rapidfuzz pyarrow
python benchmarks/run.py lines /path/to/parquet --package "$MODEL" --limit 16
```

Omit `--limit` to score the full test set. CPU is the default. Add `--device cuda` for NVIDIA GPUs. The script prints a CSV row for each volume. Redirect the output to a file to save the table and keep the overall CER visible in the terminal. It reads local files and saves no images or transcripts. Use a fresh output filename when redirecting to CSV.

| Test | Local input | Expected items | Reference characters |
|:---|:---|---:|---:|
| `lines` | 19 original Parquet files | 6,358 | 240,791 |
| `pages200` | Scans and PAGE XML | 200 | 352,164 |
| `pages96` | Scans and PAGE XML | 96 | 170,909 |
| `finland` | Test list, JPEGs and PAGE XML | 13,344 | 463,400 |

```sh
python benchmarks/run.py lines /path/to/parquet --package "$MODEL" > my-lines.csv
python benchmarks/run.py pages200 /path/to/pages --package "$MODEL"
python benchmarks/run.py pages96 /path/to/pages --package "$MODEL"
python benchmarks/run.py finland /path/to/fcr --package "$MODEL"
```

<details>
<summary>File layout and image preparation for each test</summary>

**Swedish lines.** Use the [original files](https://huggingface.co/datasets/Riksarkivet/eval_htr_out_of_domain_lines/tree/main). Volume numbers follow sorted filenames starting at 1. Hurricane receives 1,024 × 192 RGB crops resized with bilinear interpolation. Storm and Breeze receive 96-pixel-high RGB crops resized with Lanczos interpolation, preserving aspect ratio.

**Swedish pages.** Extract the image and XML archives for [Svea hovrätt](https://huggingface.co/datasets/Riksarkivet/svea_hovratt_seg), [Krigshovrätten](https://huggingface.co/datasets/Riksarkivet/krigshovrattens_dombocker_seg) and [Trolldomskommissionen](https://huggingface.co/datasets/Riksarkivet/trolldomskommissionen_seg) under a common directory. Keep one copy of each file with its original name. The runner matches the page IDs in [page_counts.csv](page_counts.csv) recursively and verifies both SHA-256 digests. The columns `in_200` and `in_96` identify sample membership. Each model column contains character edits. Blank Lion entries indicate unmeasured pages. The original run reused identical line detection across the three readers. Each standalone run performs its own detection.

**Finnish court records.** Place `test_pgs.lst`, the JPEGs and XML files from [the archive](https://zenodo.org/records/4767732) in one directory. The reader processes nonempty reference lines in XML order on the 200 listed pages, sorted by filename. Volume numbers follow sorted volume names starting at 1. For Hurricane, the script masks the area outside each line and saves the crop in memory as a JPEG at quality 93. Storm and Breeze straighten baselines to 96 pixels high. Install `kraken==7.1.1` for Storm and Breeze to handle a vertical line in the test set.

</details>

Full runs check the number of items and reference characters before writing results. The published runs used CUDA. Storm and Breeze use half precision on CUDA and single precision on CPU. Limiting the input changes batch composition and can affect individual readings. Use a short run to check installation and the full test for comparisons.
