# building_histograms/config.py
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FILES_DIR = BASE_DIR / "files"
INPUT_DIR = FILES_DIR / "input"
OUTPUT_DIR = FILES_DIR / "output"

INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# NEW: where metadata lives
METADATA_CSV = FILES_DIR / "metadata.csv"

INTERVAL_STEP = 5.0
CAP_MAX_AREA = 900.0

HIST_FIG_SIZE = (16, 10)
HIST_DPI = 300

TITLE_FONTSIZE = 14
X_AXIS_LABEL_FONTSIZE = 2
Y_AXIS_LABEL_FONTSIZE = 5
TICK_FONTSIZE = 3
BAR_LABEL_FONTSIZE = 3
SUMMARY_FONTSIZE = 14
