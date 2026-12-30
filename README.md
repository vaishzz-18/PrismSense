# PrismSense

PrismSense is an offline colour recognition backend for assistive wearable cameras. It turns a captured image into a short, speech-ready colour description. The folder-to-CSV CLI is the primary deliverable. Streamlit is an optional interactive demonstration.

## Problem and scope

A wearer requests colour information about a scene or item. Lighting, background clutter and camera position make the intended target ambiguous. PrismSense estimates visible colours and can decline when quality is poor. It cannot determine gaze, identify objects or establish safety-critical facts.

## Features

- Local CPU inference with Pillow and NumPy
- EXIF orientation correction, RGB conversion, aspect-preserving resizing and transparency masking
- Brightness and blur checks, heuristic central foreground selection with full-image fallback
- CIELAB colour clustering, named palette and secondary colour descriptions
- Deterministic batch processing, corrupt-file responses and measured per-image timings
- Optional local Streamlit interface with masks, palettes, comparison and CSV downloads

## Architecture

```text
Image -> decode and resize -> quality checks
      -> central contrast mask or full visible frame
      -> Lab clustering -> palette matching -> spoken response
```

The baseline uses the global mean Lab colour. The hybrid method samples up to 3,000 pixels and clusters them into up to five centres. Border colour estimates guide a central ellipse mask. This is a heuristic and may select the wrong region. No pretrained model or weights are required.

## Setup

Python 3.13.9 was used for the recorded Windows tests. Use a current Python version supported by the dependencies. Create a virtual environment and install the core dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

On macOS or Linux use `.venv/bin/python` in place of `.\.venv\Scripts\python`. Installation may require internet access. No model or asset download is needed for inference.

## Run the backend

```powershell
.\.venv\Scripts\python run.py --input-dir ./test_data/synthetic --output-csv ./results/results.csv
.\.venv\Scripts\python run.py --input-dir ./images --output-csv ./results/custom.csv
```

Use `--mode baseline` for the global baseline, `--recursive` for nested folders and `--help` for all options. The UTF-8 CSV contains exactly three columns.

| Column | Meaning |
| --- | --- |
| image | Path relative to the input folder |
| response | Speech-ready description or a failure message |
| time_taken_seconds | Measured decoding and prediction time in seconds |

An empty folder produces a header-only CSV. Invalid supported images receive a failure response.

## Optional Streamlit demo

```powershell
.\.venv\Scripts\python -m pip install -r requirements-demo.txt
.\.venv\Scripts\python -m streamlit run app.py
```

Open the address printed by Streamlit. The demo calls the same prediction pipeline as the CLI. Local inference works offline after setup. A publicly hosted application requires an internet connection to access. For Streamlit Community Cloud, select `app.py` as the entry point and use the platform's Streamlit environment. The core dependencies are in `requirements.txt`.

Deployment URL: pending.

Screenshots: pending genuine captures.

## Results

The recorded held-out synthetic subset contains 10 images. Primary exact-name matches were 5/10 for baseline and 9/10 for hybrid. The hybrid missed `35_purple.png` after the blur check. These are controlled synthetic results and do not establish real-world accuracy.

| Method | Mean ms | Median ms | P95 ms | Images/s |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 14.41 | 14.61 | 17.30 | 69.41 |
| Hybrid | 22.73 | 21.91 | 30.98 | 44.00 |

The CPU benchmark used 40 synthetic images on Windows 11, Python 3.13.9, Intel64 Family 6 Model 142. Peak process working set was 45,449,216 bytes. Timing includes decoding and analysis after one warm-up per method. See [benchmark](results/benchmark.json), [baseline cases](results/synthetic_heldout_baseline.csv), [hybrid cases](results/synthetic_heldout_hybrid.csv) and [figures](results/figures/).

![Primary colour accuracy](results/figures/primary-accuracy.png)

![Latency](results/figures/latency.png)

| Synthetic example | Expected | Hybrid response |
| --- | --- | --- |
| 13_yellow.png | Mostly yellow with grey | The main area is mostly yellow with some grey. |
| 35_purple.png | Mostly purple | The image is blurry. Please try again. |

## Verification and evaluation

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python scripts/verify_offline.py
.\.venv\Scripts\python scripts/benchmark.py
.\.venv\Scripts\python scripts/evaluate.py --kind synthetic --split heldout --mode hybrid
```

The offline check blocks Python socket and HTTP audit events while running the CLI. It does not sandbox native libraries. Four automated tests passed in the recorded run. To regenerate figures, install `requirements-plots.txt` and run `python scripts/plot_results.py`.

## Repository layout

```text
app.py                  Optional Streamlit demo
run.py                  Offline folder-to-CSV CLI
src/                    Pipeline, palette and demo adapter
scripts/                Dataset, evaluation and verification tools
tests/                  Automated tests
test_data/              Synthetic images and annotation manifests
results/                Recorded evaluations, benchmarks and figures
docs/                   Candidate photo collection guide
.streamlit/             Local and hosted demo configuration
```

## Data and acknowledgements

The 40 bundled images are procedurally generated with a fixed seed. They are synthetic, not photographs. No public photographs or candidate photographs are bundled. The optional Wikimedia Commons downloader records source and licence metadata. Review downloaded images and annotations before redistribution or scoring. Candidate photographs belong in `test_data/personal_photos/` with annotations in `test_data/personal.csv`.

NumPy and Pillow provide the core numerical and image operations. Streamlit is optional. See [third-party notices](THIRD_PARTY_NOTICES.md) and the project [MIT licence](LICENSE).

## Limitations

Foreground selection can fail in clutter or when the intended object is off-centre. Lighting shifts colour, and low texture can confuse the blur check. There is no object detector, calibrated confidence score or wearable hardware benchmark. Do not rely on this system for medical, traffic, electrical or food safety decisions.

## Author

Vaishnavi V Pagad

