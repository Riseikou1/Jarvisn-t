"""Export the portfolio's vector figures and optional website thumbnails."""

import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "output/pdf/Jarvisnt-Portfolio.pdf"

# One-based page number followed by the crop in PDF points from the top left.
FIGURES = {
    "attention-weight-surface": (1, 19, 264, 576, 674),
    "project-lifecycle": (2, 41, 192, 554, 289),
    "transformer-architecture": (3, 41, 187, 554, 282),
    "parameter-distribution": (3, 41, 562, 554, 707),
    "transformer-block": (4, 41, 183, 554, 765),
    "attention-window-layout": (5, 41, 182, 554, 258),
    "causal-attention-matrices": (5, 41, 273, 554, 512),
    "tokenizer-and-packing": (6, 41, 188, 554, 464),
    "training-objective-and-update": (7, 41, 181, 554, 325),
    "pretraining-curves": (7, 41, 336, 554, 548),
    "multi-gpu-training": (8, 41, 183, 554, 448),
    "pretraining-and-chat-supervision": (9, 41, 182, 554, 343),
    "chat-training-curves": (9, 307, 363, 554, 582),
    "checkpoint-evaluation": (10, 41, 180, 554, 415),
    "kv-cache-inference": (11, 41, 180, 554, 393),
    "production-deployment": (11, 41, 417, 554, 537),
}


def export_figures(pdf, destination):
    destination.mkdir(parents=True, exist_ok=True)
    reader = PdfReader(pdf)
    with TemporaryDirectory() as temporary:
        cropped = Path(temporary) / "figure.pdf"
        for name, (number, left, top, right, bottom) in FIGURES.items():
            writer = PdfWriter()
            page = writer.add_page(reader.pages[number - 1], excluded_keys=("/Annots",))
            page_height = float(page.mediabox.height)
            bounds = RectangleObject((left, page_height - bottom, right, page_height - top))
            page.mediabox = bounds
            page.cropbox = bounds
            writer.write(cropped)
            subprocess.run(
                ["pdftocairo", "-svg", "-origpagesizes", str(cropped), str(destination / f"{name}.svg")],
                check=True,
            )


def export_web_assets(pdf, destination):
    with TemporaryDirectory() as temporary:
        prefix = Path(temporary) / "preview"
        subprocess.run(
            ["pdftoppm", "-f", "1", "-l", "3", "-scale-to-y", "820",
             "-scale-to-x", "-1", "-png", str(pdf), str(prefix)],
            check=True,
        )
        for index, path in enumerate(sorted(prefix.parent.glob("preview-*.png")), 1):
            with Image.open(path) as image:
                image.save(destination / f"portfolio-page-{index}.webp", quality=88, method=6)
    shutil.copyfile(pdf, destination / "Jarvisnt-Portfolio.pdf")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, default=PDF)
    parser.add_argument("--destination", type=Path, default=ROOT / "portfolio/assets/figures")
    parser.add_argument("--web-public", type=Path, help="Also refresh the website's existing PDF and previews.")
    args = parser.parse_args()
    export_figures(args.pdf, args.destination)
    if args.web_public is not None:
        export_web_assets(args.pdf, args.web_public)


if __name__ == "__main__":
    main()
