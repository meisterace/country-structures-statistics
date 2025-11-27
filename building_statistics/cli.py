# building_histograms/cli.py
import argparse

from pathlib import Path
from . import config
from .core import process_directory

def main():
    parser = argparse.ArgumentParser(
        description="Generate building-area histograms from GeoJSON structure files."
    )

    parser.add_argument(
        "--input-dir",
        type=str,
        default=str(config.INPUT_DIR),
        help=f"Folder with GeoJSON files (default: {config.INPUT_DIR})",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(config.OUTPUT_DIR),
        help=f"Folder for Excel/PDF outputs (default: {config.OUTPUT_DIR})",
    )
    parser.add_argument(
        "--step",
        type=float,
        default=config.INTERVAL_STEP,
        help=f"Bin width in sqm (default: {config.INTERVAL_STEP})",
    )
    parser.add_argument(
        "--cap",
        type=float,
        default=config.CAP_MAX_AREA,
        help=f"Cap area in sqm for '>' bin (default: {config.CAP_MAX_AREA})",
    )

    args = parser.parse_args()

    process_directory(
        input_dir=Path(args.input_dir),
        output_dir=Path(args.output_dir),
        step=args.step,
        cap=args.cap,
    )


if __name__ == "__main__":
    main()
