"""Generate three synthetic photos for a quick scanner demo."""

from pathlib import Path

import cv2
import numpy as np


if __name__ == "__main__":
    output = Path("demo")
    output.mkdir(exist_ok=True)
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 2, (220, 320))
    clean = np.clip(np.linspace(95, 155, 320) + noise, 0, 255).astype(np.uint8)
    scratch = clean.copy()
    cv2.line(scratch, (60, 75), (250, 135), 32, 3)
    pit = clean.copy()
    cv2.circle(pit, (170, 110), 6, 24, -1)
    for name, image in (("clean", clean), ("scratch", scratch), ("pit", pit)):
        if not cv2.imwrite(str(output / f"{name}.png"), image):
            raise OSError(f"Could not write {name}.png")
