# Metal Surface Scanner

Batch-inspect close-up photos of metal surfaces with OpenCV. The scanner estimates the local lighting in each image, finds connected areas that differ sharply from their surroundings, and draws a box around each candidate. It needs one photo per part and no reference images.

## Quick start

Use Python 3.10 or later.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python make_demo.py
python scanner.py demo results
```

Open `results/report.csv` for one row per image. The synthetic clean sample should show `clear`, and the scratch and pit samples should show `review`. Every successfully processed image gets a PNG overlay. A damaged or unreadable file gets an `error` row, and the scanner continues with the remaining images before returning exit code 1.

## Inspect your photos

```bash
python scanner.py ./part-photos ./results --window 31 --threshold 26 --min-area 12
```

Crop photos to the metal surface and keep the camera distance and diffuse lighting consistent. Increase `--threshold` to suppress low-contrast variation or `--min-area` to ignore isolated specks. Adjust `--window` to match the scale of the features you want to detect.

The scanner flags brightness anomalies for review. Part edges, engraved markings, reflections, and texture can produce flags. Broad or low-contrast defects may be missed. The demo uses synthetic images. Validate settings against labeled photos from your own setup before using the results for quality decisions.
