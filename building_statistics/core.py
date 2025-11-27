# building_histograms/core.py
from pathlib import Path
import math
import warnings

import fiona
from fiona.errors import FionaDeprecationWarning
import pandas as pd
import matplotlib.pyplot as plt

from . import config

# Silence Fiona deprecation noise
warnings.filterwarnings("ignore", category=FionaDeprecationWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

def normalize_text(s: str):
    """Lowercase and remove non-alphanumeric characters."""
    return "".join(ch for ch in s.lower() if ch.isalnum())

# --- Metadata loading from CSV --- #

def load_metadata():
    """
    Load metadata from files/metadata.csv.
    Expected columns: key, population, land_area_km2
    Returns a dict: { "key_lower": {"population": int|None, "land_area_km2": float|None}, ... }
    """
    meta = {}
    if not config.METADATA_CSV.exists():
        print(f"No metadata file found at: {config.METADATA_CSV} (summary will omit population/land size).")
        return meta

    try:
        df = pd.read_csv(config.METADATA_CSV)
    except Exception as e:
        print(f"Could not read metadata CSV: {e}")
        return meta

    required_cols = {"key", "population", "land_area_km2"}
    missing = required_cols - set(df.columns)
    if missing:
        print(f"Metadata CSV is missing columns: {', '.join(missing)}")
        return meta

    for _, row in df.iterrows():
        key = str(row["key"]).strip().lower()
        if not key:
            continue

        pop_raw = row["population"]
        land_raw = row["land_area_km2"]

        # --- population: allow commas and strings ---
        population = None
        if pd.notna(pop_raw):
            pop_str = str(pop_raw).replace(",", "").strip()
            if pop_str != "":
                try:
                    population = int(float(pop_str))
                except (TypeError, ValueError):
                    population = None

        # --- land area: allow commas and strings ---
        land_area_km2 = None
        if pd.notna(land_raw):
            land_str = str(land_raw).replace(",", "").strip()
            if land_str != "":
                try:
                    land_area_km2 = float(land_str)
                except (TypeError, ValueError):
                    land_area_km2 = None

        meta[key] = {
            "population": population,
            "land_area_km2": land_area_km2,
        }

    return meta

# Load once, reused for all files
METADATA = load_metadata()

METADATA = load_metadata()
print(f"[DEBUG] Loaded {len(METADATA)} metadata rows from {config.METADATA_CSV}")

def get_metadata_for_stem(stem: str):
    """
    Match metadata row based on filename stem (robust, case-insensitive).
    Normalizes both sides to remove spaces, dashes, underscores, etc.
    """
    stem_norm = normalize_text(stem)
    print(f"[DEBUG] Matching metadata for file stem '{stem}' (norm='{stem_norm}')")

    for key, vals in METADATA.items():
        key_norm = normalize_text(key)
        if key_norm in stem_norm:
            print(f"[DEBUG]  Matched metadata key '{key}' (norm='{key_norm}')")
            return vals

    print(f"[DEBUG]  No metadata match for file '{stem}'")
    return {"population": None, "land_area_km2": None}

def collect_areas(geojson_path: Path):
    """Return a list of valid (positive) area_sqm values from a GeoJSON."""
    areas = []
    with fiona.open(geojson_path, "r") as src:
        for feat in src:
            props = feat.get("properties") or {}
            val = props.get("area_sqm")
            try:
                area = float(val)
            except (TypeError, ValueError):
                continue
            if area > 0:
                areas.append(area)
    return areas


def build_bins_with_cap(areas, step: float, cap: float):
    """
    Build bins of width 'step' up to 'cap'.
    Returns:
        bin_edges:     list of upper edges [step, 2*step, ...] up to <=cap
        counts:        list of counts per bin (same length)
        greater_count: number of buildings with area > cap
    """
    if not areas:
        return [], [], 0

    max_area = max(areas)
    effective_max = min(max_area, cap)
    if effective_max <= 0:
        return [], [], 0

    num_bins = int(math.ceil(effective_max / step))
    if num_bins < 1:
        num_bins = 1

    bin_edges = [(i + 1) * step for i in range(num_bins)]
    counts = [0] * num_bins
    greater_count = 0

    for area in areas:
        if area <= 0:
            continue
        if area > cap:
            greater_count += 1
            continue

        bin_idx = int(math.ceil(area / step)) - 1
        if bin_idx < 0:
            continue
        if bin_idx >= num_bins:
            bin_idx = num_bins - 1
        counts[bin_idx] += 1

    return bin_edges, counts, greater_count


def intervals_and_counts_to_df(bin_edges, counts, step, cap, greater_count):
    """Create DataFrame with human-readable intervals and counts."""
    rows = []
    lower = 0.0
    for upper, count in zip(bin_edges, counts):
        interval_label = f"{int(lower)}–{int(upper)}"
        rows.append(
            {
                "interval_sqm": interval_label,
                "lower_bound": lower,
                "upper_bound": upper,
                "count": count,
            }
        )
        lower = upper

    if greater_count > 0:
        rows.append(
            {
                "interval_sqm": f">{int(cap)}",
                "lower_bound": cap,
                "upper_bound": None,
                "count": greater_count,
            }
        )

    return pd.DataFrame(rows)


def make_histogram_pdf(
    bin_edges,
    counts,
    greater_count,
    step,
    cap,
    total_count,
    land_area_km2,
    population,
    title,
    pdf_path: Path,
):
    """Create bar-chart histogram as a PDF."""
    if not bin_edges and greater_count == 0:
        print(f"  No data; skipping plot for {title}")
        return

    labels = []
    plot_counts = []

    lower = 0.0
    for upper, c in zip(bin_edges, counts):
        labels.append(f"{int(lower)}–{int(upper)}")
        plot_counts.append(c)
        lower = upper

    if greater_count > 0:
        labels.append(f">{int(cap)}")
        plot_counts.append(greater_count)

    x_positions = range(len(labels))

    fig, ax = plt.subplots(
        figsize=config.HIST_FIG_SIZE, dpi=config.HIST_DPI
    )
    bars = ax.bar(x_positions, plot_counts)

    country_name = title.replace("_", " ").replace("-", " ").title()
    ax.set_title(
        f"{country_name} Structures",
        fontsize=config.TITLE_FONTSIZE,
        pad=20,
    )
    ax.set_xlabel("Intervals (sqm)", fontsize=config.X_AXIS_LABEL_FONTSIZE, labelpad=10)
    ax.set_ylabel(
        "Number of buildings",
        fontsize=config.Y_AXIS_LABEL_FONTSIZE,
        labelpad=10,
    )

    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(
        labels,
        rotation=45,
        ha="right",
        fontsize=config.TICK_FONTSIZE,
    )
    ax.tick_params(axis="y", labelsize=config.TICK_FONTSIZE)

    if plot_counts:
        max_height = max(plot_counts)
        ax.set_ylim(0, max_height * 1.15 if max_height > 0 else 1)

    max_height = max(plot_counts) if plot_counts else 0
    offset = max(int(max_height * 0.02), 1)

    for rect, c in zip(bars, plot_counts):
        height = rect.get_height()
        if height == 0:
            continue
        ax.text(
            rect.get_x() + rect.get_width() / 2.0,
            height + offset,
            f"{c}",
            ha="center",
            va="bottom",
            rotation=90,
            fontsize=config.BAR_LABEL_FONTSIZE,
        )

        lines = [f"Total buildings: {total_count:,}"]
    if population is not None:
        lines.append(f"Population: {population:,}")
    if land_area_km2 is not None:
        lines.append(f"Land size: {land_area_km2:,} km²")

    summary_text = "\n".join(lines)
    print(f"[DEBUG]  Summary box text:\n{summary_text}")

    summary_text = "\n".join(lines)
    ax.text(
        0.98,
        0.98,
        summary_text,
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=config.SUMMARY_FONTSIZE,
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
    )

    fig.tight_layout()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight")
    plt.close(fig)


def get_population_from_stem(stem: str):
    stem_lower = stem.lower()
    for key, value in config.POPULATION_BY_NAME.items():
        if key.lower() in stem_lower:
            return value
    return None


def get_land_size_from_stem(stem: str):
    stem_lower = stem.lower()
    for key, value in config.LAND_SIZE_BY_NAME.items():
        if key.lower() in stem_lower:
            return value
    return None


def process_file(
    geojson_path: Path,
    output_dir: Path,
    step: float,
    cap: float,
):
    stem = geojson_path.stem
    print(f"\nProcessing: {geojson_path.name}")

    areas = collect_areas(geojson_path)
    if not areas:
        print("  No valid area_sqm values found; skipping.")
        return

    total_count = len(areas)

    bin_edges, counts, greater_count = build_bins_with_cap(areas, step, cap)
    df = intervals_and_counts_to_df(bin_edges, counts, step, cap, greater_count)

    # NEW: get metadata from CSV
    meta = get_metadata_for_stem(stem)
    population = meta["population"]
    land_area_km2 = meta["land_area_km2"]

    output_dir.mkdir(parents=True, exist_ok=True)

    excel_path = output_dir / f"{stem}_area_histogram_bins.xlsx"
    df.to_excel(excel_path, index=False)
    print(f"  Excel written to: {excel_path}")

    pdf_path = output_dir / f"{stem}_area_histogram.pdf"
    make_histogram_pdf(
        bin_edges=bin_edges,
        counts=counts,
        greater_count=greater_count,
        step=step,
        cap=cap,
        total_count=total_count,
        land_area_km2=land_area_km2,
        population=population,
        title=stem,
        pdf_path=pdf_path,
    )
    meta = get_metadata_for_stem(stem)
    population = meta["population"]
    land_area_km2 = meta["land_area_km2"]
    print(f"[DEBUG]  Using population={population}, land_area_km2={land_area_km2}")

    print(f"  PDF histogram written to: {pdf_path}")
    print(f"  Total buildings counted: {total_count:,}")

def process_directory(
    input_dir: Path,
    output_dir: Path,
    step: float = config.INTERVAL_STEP,
    cap: float = config.CAP_MAX_AREA,
):
    """Process all *.geojson files in a directory."""
    if not input_dir.exists():
        print(f"Input directory not found: {input_dir}")
        return

    geojson_files = sorted(input_dir.glob("*.geojson"))
    if not geojson_files:
        print(f"No .geojson files found in: {input_dir}")
        return

    # Prioritise names with 'specified_country'
    geojson_files.sort(
        key=lambda p: (0 if "specified_country" in p.name.lower() else 1, p.name.lower())
    )

    print("Files to process (specified_country first if present):")
    for p in geojson_files:
        print(f"  - {p.name}")

    for path in geojson_files:
        process_file(path, output_dir, step, cap)

    print("\nAll done.")
