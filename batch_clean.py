import os
import glob
import shutil
import logging
from datetime import datetime

import pandas as pd

INPUT_DIR = "data/input"
OUTPUT_DIR = "data/output"
ARCHIVE_DIR = "data/archive"

# values people type when data is missing
missing_values = ["", "na", "n/a", "null", "none", "-", "?"]

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("logs/batch.log"), logging.StreamHandler()],
    force=True
)


def clean_data(df):
    # column names -> lowercase with underscores
    df.columns = df.columns.str.strip().str.lower()
    df.columns = df.columns.str.replace(r"\W+", "_", regex=True).str.strip("_")

    # remove extra spaces and replace things like "N/A" with a real blank
    text_cols = [c for c in df.columns if pd.api.types.is_string_dtype(df[c].dtype)]
    for col in text_cols:
        df[col] = df[col].str.strip()
        df[col] = df[col].mask(df[col].str.lower().isin(missing_values))

    df = df.dropna(how="all")
    df = df.dropna(axis=1, how="all")
    df = df.drop_duplicates()

    for col in df.columns:
        if "date" in col:
            df[col] = pd.to_datetime(df[col], dayfirst=True, errors="coerce")

    # if most of a column is numbers (after removing , and currency signs) convert it
    text_cols = [c for c in df.columns if pd.api.types.is_string_dtype(df[c].dtype)]
    for col in text_cols:
        nums = pd.to_numeric(df[col].str.replace(r"[,€$£]", "", regex=True), errors="coerce")
        if nums.notna().sum() >= 0.8 * df[col].notna().sum():
            df[col] = nums

    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        elif pd.api.types.is_string_dtype(df[col].dtype):
            df[col] = df[col].fillna("Unknown")

    return df.reset_index(drop=True)


def process_file(path):
    name = os.path.basename(path)

    df = pd.read_csv(path, dtype=str)
    before = len(df)
    df = clean_data(df)

    out_path = os.path.join(OUTPUT_DIR, name.replace(".csv", "_cleaned.csv"))
    df.to_csv(out_path, index=False)

    # move the raw file so it doesn't get cleaned again next time
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.move(path, os.path.join(ARCHIVE_DIR, f"{stamp}_{name}"))

    logging.info(f"{name}: {before} rows -> {len(df)} rows")


def main():
    for folder in [INPUT_DIR, OUTPUT_DIR, ARCHIVE_DIR]:
        os.makedirs(folder, exist_ok=True)

    files = glob.glob(os.path.join(INPUT_DIR, "*.csv"))
    if not files:
        logging.info("No files found in input folder")
        return

    logging.info(f"Starting batch - {len(files)} file(s)")
    failed = 0
    for f in files:
        try:
            process_file(f)
        except Exception as e:
            logging.error(f"Could not process {f}: {e}")
            failed += 1

    logging.info(f"Batch done - {len(files) - failed} ok, {failed} failed")


if __name__ == "__main__":
    main()
