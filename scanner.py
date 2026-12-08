"""Find localized brightness anomalies in close-up metal surface photos."""

import argparse
import csv
from pathlib import Path

import cv2
import numpy as np


IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}
FIELDS = ("image", "status", "regions", "area_px", "overlay", "error")


def inspect(image, window, threshold, min_area):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    background = cv2.GaussianBlur(gray, (window, window), 0)
    residual = cv2.absdiff(gray, background)
    mask = (residual >= threshold).astype(np.uint8)
    count, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    overlay = image.copy()
    regions = 0
    area = 0
    for x, y, width, height, size in stats[1:count]:
        if size < min_area:
            continue
        regions += 1
        area += int(size)
        cv2.rectangle(overlay, (x, y), (x + width - 1, y + height - 1), (0, 80, 255), 2)
    return overlay, regions, area


def scan_batch(source, output, window, threshold, min_area):
    images = sorted(
        path for path in source.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_TYPES
    )
    if not images:
        raise ValueError(f"No supported images found in {source}")

    output.mkdir(parents=True, exist_ok=True)
    had_errors = False
    with (output / "report.csv").open("w", newline="", encoding="utf-8") as report:
        writer = csv.DictWriter(report, fieldnames=FIELDS)
        writer.writeheader()
        for path in images:
            try:
                image = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
                if image is None:
                    raise ValueError("Could not decode image")
                overlay, regions, area = inspect(image, window, threshold, min_area)
                overlay_name = f"{path.name}.overlay.png"
                encoded, data = cv2.imencode(".png", overlay)
                if not encoded:
                    raise ValueError("Could not encode overlay")
                (output / overlay_name).write_bytes(data.tobytes())
                writer.writerow(dict(
                    image=path.name, status="review" if regions else "clear",
                    regions=regions, area_px=area, overlay=overlay_name,
                ))
            except (OSError, ValueError, cv2.error) as error:
                had_errors = True
                writer.writerow(dict(image=path.name, status="error", error=str(error)))
    return int(had_errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Folder of surface photos")
    parser.add_argument("output", type=Path, help="Separate folder for the CSV and overlays")
    parser.add_argument("--window", type=int, default=31, help="Odd background blur width, in pixels")
    parser.add_argument("--threshold", type=int, default=26, help="Brightness difference, from 1 to 255")
    parser.add_argument("--min-area", type=int, default=12, help="Minimum connected area, in pixels")
    args = parser.parse_args()
    if args.window < 3 or args.window % 2 == 0:
        parser.error("--window must be an odd integer of at least 3")
    if not 1 <= args.threshold <= 255 or args.min_area < 1:
        parser.error("--threshold must be 1–255 and --min-area must be positive")
    if args.source.resolve() == args.output.resolve():
        parser.error("Use a separate output folder")
    try:
        return scan_batch(args.source, args.output, args.window, args.threshold, args.min_area)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
