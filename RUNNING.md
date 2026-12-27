# Run Swedish Eagle V1

[Overview](README.md) / Local inference

Hurricane, Storm and Breeze share the same command line. Each archive contains one model, its page analysis tools and the Python code required to run it. Inference runs locally on a CPU or NVIDIA GPU. The command-line help and the review interface are in Swedish.

## Install a model

Download the ZIP for [Hurricane](https://huggingface.co/vsundstrom/swedish-eagle-v1-hurricane), [Storm](https://huggingface.co/vsundstrom/swedish-eagle-v1-storm) or [Breeze](https://huggingface.co/vsundstrom/swedish-eagle-v1-breeze) from its model card. Use Python 3.12. Compare the archive’s SHA-256 digest with [SHA256SUMS](SHA256SUMS), then extract the ZIP and open the directory containing `read.py`. Use a separate environment for each model.

<details>
<summary>Check the archive on Linux, macOS or Windows</summary>

For Hurricane, run the command for your platform in the download directory. Substitute `Storm` or `Breeze` for the other archives.

| Platform | Command |
|---|---|
| Linux | `sha256sum Swedish-Eagle-V1-Hurricane.zip` |
| macOS | `shasum -a 256 Swedish-Eagle-V1-Hurricane.zip` |
| PowerShell | `Get-FileHash Swedish-Eagle-V1-Hurricane.zip -Algorithm SHA256` |

</details>

**Linux and macOS**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Install dependencies and verify the package**

For a CPU-only installation on Linux or Windows, you can first run `python -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu`. For NVIDIA GPUs, select a [CUDA-compatible PyTorch build](https://pytorch.org/get-started/locally/) first. For PDF support, use `requirements-pdf.txt` in the install command.

```sh
python -m pip install -r requirements.txt
python -m swedish_eagle.verify
```

Verification checks the files listed in the model manifest and loads the reader on CPU. Run `python read.py --help` for the options supported by the installed model.

## Transcribe a document

Replace the example filenames with paths to your scans. The default command writes text to the terminal. Use a new output path for each export.

```sh
python read.py page.jpg
python read.py line.png --line
python read.py register.pdf --frame 3
```

Use `--line` for a single cropped line. Page numbering starts at 1 for PDF and multipage TIFF files. Add `--device cpu` or `--device cuda` to select a device explicitly.

### Review a page

```sh
python read.py page.jpg --format review -o review.html
```

Open `review.html` locally and compare the scan with the transcription. Check names, dates, marginal notes and column boundaries. The HTML embeds the scan, so treat it like the original document. For a multipage input, select one page with `--frame`.

### Export structured text

```sh
python read.py spread.jpg --tables facing --format json --words -o spread.jsonl
python read.py ledger.jpg --tables across --format page -o ledger-output
```

The first command writes one JSON record per page with estimated word positions. The second writes PAGE XML, a rendered PNG and a JSON report for each page.

### Choose a layout

| Option | Use for |
|---|---|
| `--tables auto` | Automatic layout selection, the default |
| `--tables facing` | Two independent pages in one scan |
| `--tables across` | A single table spanning both pages |
| `--tables off` | Continuous prose |

For low-resolution scans, try `--small-print` and compare the result with the default. For a quick first pass, `--quick` uses one detection scale and one reading per line. The published scores use the default settings.
