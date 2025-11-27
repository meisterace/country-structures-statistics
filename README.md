# Country Structures Statistics

The **Country Structures Statistics** project analyzes building footprint data for countries or regions.  
It reads GeoJSON structure files, extracts building areas, groups them into size intervals, and generates:

- Excel tables of area distribution  
- PDF histograms with labeled bars  
- Summary boxes including population and land area  
- Fully automated batch processing through a CLI

All inputs and metadata are stored under the `files/` directory for easy use and portability.

---

## Features

- **GeoJSON Input Processing**  
  Automatically scans `files/input/` for *.geojson files containing building footprints.

- **Area Binning (0–900 sqm)**  
  Groups building areas into fixed-size intervals (default: 5 sqm) and handles >900 sqm overflow.

- **Excel Export**  
  Saves an interval/count table for each region to `files/output/`.

- **PDF Histogram Generation**  
  Produces clear, labeled bar charts with:
  - total building count  
  - optional population  
  - optional land area (km²)  
  Metadata comes from `files/metadata.csv`.

- **Metadata Matching**  
  Each GeoJSON file is automatically matched to a row in `metadata.csv` (case-insensitive).

- **CLI Support**  
  Run everything with one command or the VS Code "Run" button.

## Installation and Setup
To set up and install the necessary packages for running the **Country Structures Statistics** project, follow these steps:

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/yourusername/country_structures_statistics.git
   cd country_structures_statistics
   ```

2. **Create a Virtual Environment (optional):**
   It is recommended to use a virtual environment to manage dependencies.
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install Required Packages:**
   If there is a `requirements.txt` file, you can install all required Python packages using:
   ```bash
   pip install -r requirements.txt
   ```

## Basic Usage
Here's how you can run the main script to initiate the statistical processing:

```bash
python main.py
```

Ensure that the input files are in the correct directory as specified in the `config.py` settings.

## Configuration
The configuration for the project is mostly managed within the `config.py` file located in the `building_statistics` directory. This file allows you to set various parameters, such as:

- **Input File Path**: The path from which the input data, such as CSV files, will be read.
- **Output File Path**: The location where processed files and generated histograms will be saved.

Example contents of `config.py`:
```python
INPUT_FILE = 'files/input/metadata.csv'
OUTPUT_DIR = 'files/output/'
