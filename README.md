# PrismSense

PrismSense is an offline colour recognition backend for assistive wearable cameras. It converts a captured image into a short, speech-ready description. The folder-to-CSV CLI is the primary deliverable. Streamlit is an optional demonstration.

## Problem and scope

A wearer may want the colour of an item in front of them. Background clutter, lighting and camera position make the intended target uncertain. PrismSense estimates visible colours and can return a quality warning. It cannot determine gaze, identify objects or establish safety-critical facts.

## Features and architecture

- CPU inference using NumPy and Pillow
- EXIF orientation correction, RGB conversion, aspect-preserving resizing and transparency masking
- Brightness and blur checks, central contrast selection with a full-frame fallback
- CIELAB colour clustering, named colours and secondary colour descriptions
- Batch processing with measured timings and corrupt-file handling
- Optional Streamlit demo with masks, palettes, comparison and CSV downloads

~~~text
Image -> decode and resize -> quality checks
      -> region selection -> colour analysis -> response -> CSV or demo
~~~

The baseline names the global mean Lab colour. The hybrid method selects a central region using contrast against the border when its mask passes checks. It samples up to 3,000 pixels and clusters them into up to five centres. Named groups are merged and small groups suppressed. These heuristics do not establish object identity or user intent.

## Installation

The recorded Windows benchmark used Python 3.13.9. Install a current Python version supported by the dependency ranges in requirements.txt. Internet access may be needed for installation. No model weights, API keys or extra inference assets are required.

### Windows PowerShell

~~~powershell
python -m venv .venv
./.venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
~~~

If PowerShell blocks activation, use `./.venv/Scripts/python.exe` in place of `python` in the commands below.

### Linux and macOS

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
~~~

## Offline execution

From the project root, run

~~~bash
python run.py --input-dir ./images --output-csv ./results/custom.csv
~~~

Replace `./images` with your image folder. To try the bundled synthetic images:

~~~bash
python run.py --input-dir ./test_data/synthetic --output-csv ./results/results.csv
~~~

Use `--mode baseline` for the baseline, `--recursive` for nested folders and `--help` for all options. Inference uses local files after setup and needs no network connection.

| CSV column | Meaning |
| --- | --- |
| image | Path relative to the input directory |
| response | Speech-ready description or failure warning |
| time_taken_seconds | Measured decoding and prediction time in seconds |

An empty directory produces a header-only CSV. Corrupt supported images receive a failure response. A missing input directory produces a CLI error.

## Optional Streamlit demo

With the virtual environment active:

~~~bash
python -m pip install -r requirements-demo.txt
python -m streamlit run app.py
~~~

Open the local address printed in the terminal. Upload a single image or a batch, compare methods and download the CSV. The demo calls the same prediction function as the CLI. Local inference works offline after setup. A hosted app requires internet access, and uploaded images are processed on the hosting server.

For Streamlit Community Cloud, select repository `vaishzz-18/PrismSense`, branch `main` and entry point `app.py`. The platform supplies Streamlit and installs the core dependencies from requirements.txt. No secrets or inference API are required.

Live demo: [PrismSense on Streamlit](https://prismsense.streamlit.app/).

### Application screenshots

The screenshots show the deployed demo's responses, selected pixels and palette. The displayed timings are individual runs. These screenshots are demonstration material and are not candidate-captured evaluation photographs.

![Green tree response and selected region](docs/screenshots/green-tree.png)

![Red mug response and selected region](docs/screenshots/red-mug-response.png)

![Red mug palette and colour share](docs/screenshots/red-mug-palette.png)

## Efficiency and results

The pipeline uses a bounded working resolution of 320 pixels by default, up to 3,000 clustering samples and at most 12 iterations. It processes images sequentially and loads no neural weights. Decoding large input images can still use additional memory.

The held-out synthetic subset contains 10 images. Exact primary colour matches were 5/10 for baseline and 9/10 for hybrid. The hybrid returned a blur warning for `35_purple.png`. These results do not establish real-world accuracy.

| Method | Mean ms | Median ms | P95 ms | Images/s |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 14.41 | 14.61 | 17.30 | 69.41 |
| Hybrid | 22.73 | 21.91 | 30.98 | 44.00 |

The benchmark used 40 synthetic images on Windows 11, Python 3.13.9, Intel64 Family 6 Model 142. Peak process working set was 45,449,216 bytes across the benchmark process. Timing includes decoding and analysis after one warm-up per method. These are CPU measurements, not wearable measurements.

[Benchmark data](results/benchmark.json) | [Baseline cases](results/synthetic_heldout_baseline.csv) | [Hybrid cases](results/synthetic_heldout_hybrid.csv)

![Primary colour accuracy](results/figures/primary-accuracy.png)

![Latency](results/figures/latency.png)

## Verification

~~~bash
python -m unittest discover -s tests -v
python scripts/verify_offline.py
python scripts/benchmark.py
python scripts/evaluate.py --kind synthetic --split heldout --mode hybrid
~~~

The offline check blocks Python socket and HTTP audit events during the CLI run. It does not sandbox native libraries. To regenerate figures, install `requirements-plots.txt` and run `python scripts/plot_results.py`.

## Repository layout

~~~text
app.py                  Optional Streamlit demo
run.py                  Offline folder-to-CSV CLI
src/                    Pipeline, palette and demo adapter
scripts/                Dataset and evaluation tools
tests/                  Automated tests
test_data/              Synthetic images and annotation manifests
results/                Recorded evaluations, benchmarks and figures
docs/                   Technical report and photo collection guide
.streamlit/             Demo configuration
~~~

## Dataset and acknowledgements

The 40 bundled images are procedurally generated synthetic images, not photographs. No public or candidate photographs are bundled. The optional Wikimedia Commons downloader records source and licence metadata. Review images and annotations before redistribution or scoring.

Candidate photographs and their evaluation remain pending. Place authentic captures in `test_data/personal_photos/` and annotate them in `test_data/personal.csv`. See the [collection guide](docs/photo_collection_guide.md).

NumPy and Pillow provide core numerical and image operations. Streamlit is optional. See [third-party notices](THIRD_PARTY_NOTICES.md) and the [MIT licence](LICENSE).

## Limitations and future improvements

Foreground selection can fail in clutter or for off-centre objects. Lighting shifts colour, and low texture can confuse the blur check. The system has no object detector or calibrated confidence score. It has not been benchmarked on wearable hardware.

Future work includes evaluating authentic wearable-view photographs, validating illumination correction and quality thresholds, and measuring performance and usability on target hardware. Do not rely on this system for medical, traffic, electrical or food safety decisions.

## Technical report

Read the [official technical report](docs/PrismSense_Technical_Report.pdf).

## Author

Vaishnavi V Pagad

