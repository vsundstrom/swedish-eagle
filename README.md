<h1 align="center">
  <a href="assets/eagle-light.svg#gh-light-mode-only"><img src="assets/eagle-light.svg#gh-light-mode-only" alt="Swedish Eagle V1" width="420"></a>
  <a href="assets/eagle-dark.svg#gh-dark-mode-only"><img src="assets/eagle-dark.svg#gh-dark-mode-only" alt="Swedish Eagle V1" width="420"></a>
</h1>

<p align="center"><strong>Handwriting recognition for historical Swedish documents</strong></p>
<p align="center">
  <a href="https://huggingface.co/collections/vsundstrom/swedish-eagle-v1-6b3117cf4fdd601f517ac540"><strong>Download on Hugging Face</strong></a> &nbsp;
  <a href="#models">Models</a> &nbsp;
  <a href="#quickstart">Quickstart</a> &nbsp;
  <a href="benchmarks/README.md">Benchmarks</a> &nbsp;
  <a href="SOURCES.md">Sources</a> &nbsp;
  <a href="assets/Swedish-Eagle-V1.mp4">Film (MP4)</a>
</p>

https://github.com/user-attachments/assets/67e11764-11a9-43b1-877c-bc01e3ff58f9

Swedish Eagle V1 turns scans of handwritten Swedish documents into searchable text. It reads individual lines, full pages and two-page spreads. Everything runs locally, including the side-by-side review of the scan and transcription.

## Models

Start with **Hurricane** for the most accurate transcription. In our tests, **Storm** read 3.2 times as many lines per second as Hurricane. **Breeze** is the smallest and fastest of the three.

| Model | Parameters | CER on 6,358 lines | CER on 200 pages | Lines/s |
|:---|---:|---:|---:|---:|
| [Hurricane](https://huggingface.co/vsundstrom/swedish-eagle-v1-hurricane) | 199.49M | **4.78%** | **6.11%** | 18.8 |
| [Storm](https://huggingface.co/vsundstrom/swedish-eagle-v1-storm) | 34.27M | 6.03% | 7.19% | 60.1 |
| [Breeze](https://huggingface.co/vsundstrom/swedish-eagle-v1-breeze) | **6.62M** | 8.49% | 8.47% | **123.1** |

A **character error rate (CER)** of 5% means it took five edits per 100 characters to match the reference text. Lower is better.

The [line test](benchmarks/README.md#handwritten-lines) measures transcription alone. The [200-page test](benchmarks/README.md#full-pages) also checks whether the model finds the lines and reads them in order. [Speed](benchmarks/README.md#throughput) is in cropped lines per second on one RTX 2080 Ti.

## Quickstart

Download a model from the table above, extract the ZIP and [install the dependencies](RUNNING.md#install-a-model) with Python 3.12. Each download includes the weights and code to run the model on a CPU or NVIDIA GPU.

Open a terminal in the folder containing `read.py`. Replace `page.jpg` with the path to your scan.

```sh
# Print the transcription
python read.py page.jpg

# Review the text alongside the scan
python read.py page.jpg --format review -o review.html
```

Open `review.html` in your browser to check names, dates and column order. The [user guide](RUNNING.md) covers PDFs, tables, two-page spreads and exports to JSONL or PAGE XML.

## How Hurricane compares with Swedish Lion Large

### Swedish line recognition

On [6,358 lines from Riksarkivet](https://huggingface.co/datasets/Riksarkivet/eval_htr_out_of_domain_lines), Hurricane came within **0.08 percentage points** of Swedish Lion Large with **60.6% fewer parameters**.

| Model | Parameters | Character error rate |
|:---|---:|---:|
| Hurricane | 199.49M | 4.78% |
| Swedish Lion Large | 505.97M | 4.70% |

Hurricane’s count includes page analysis. Lion Large’s count covers the line reader alone. Both models could reread long lines. We used earlier results on this test to improve how Eagle handles those lines.

[![Character accuracy by parameter count on a linear scale. Hurricane reaches 95.22% at 199.49M parameters and Lion Large reaches 95.30% at 505.97M.](assets/inline/accuracy.png)](assets/accuracy.png)

The chart shows **character accuracy** (100% minus CER), so higher is better. Apex is the private model we used to train all three Eagle readers. [How we compared the models](benchmarks/README.md#swedish-lion-baselines)

We also tested [13,344 lines of Swedish handwriting from Finnish court records](benchmarks/README.md#finnish-court-records). Hurricane scored 4.33% CER and Lion Large scored 3.96%.

### Full pages

The **200-page test** compares the three Eagle models. For the [**96-page comparison**](benchmarks/README.md#full-pages) with Lion Large, we used a different sample that shares 51 pages with the larger test.

| Model | CER on 200 pages | CER on 96 pages |
|:---|---:|---:|
| Hurricane | 6.11% | **5.92%** |
| Swedish Lion Large | Not tested | 6.79% |

Across those 96 pages, Hurricane made **12.8% fewer character errors**. Hurricane used its own page analysis. Lion Large relied on an earlier version of Eagle to find the lines and put them in order.

[![Hurricane made 12.8% fewer character errors on the 96-page test. CER was 5.92% for Hurricane and 6.79% for Lion Large with an earlier Eagle layout system.](assets/inline/hurricane-pages.png)](assets/hurricane-pages.png)

Hurricane made fewer errors in 8 of 12 volumes. The [confidence interval](benchmarks/README.md#full-pages) includes zero, so we can’t tell whether that lead would hold on other collections.

[See all benchmark results](benchmarks/README.md) or run `python benchmarks/scores.py` to check the totals without downloading a model.

## License and credits

Swedish Eagle is an independent project built on work by [Riksarkivet](https://huggingface.co/Riksarkivet) and [Kansallisarkisto](https://huggingface.co/Kansallisarkisto).

- [CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers Swedish Eagle’s contributions to the model weights.
- [Apache 2.0](LICENSE) covers the original code. Storm also includes modified Multicentury weights under Apache 2.0.

[Model origins and data sources](SOURCES.md) · [Attribution and third-party terms](NOTICE.md)
