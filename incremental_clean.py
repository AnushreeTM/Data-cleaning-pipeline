import os
import json
import logging

import pandas as pd

SOURCE_FILE = "data/source/sales.csv"
OUTPUT_FILE = "data/output/sales_cleaned.csv"
STATE_FILE = "state/last_run.json"

# change these two to match your dataset
DATE_COL = "order_date"
ID_COL = "order_id"

missing_values = ["", "na", "n/a", "null", "none", "-", "?"]

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("logs/incremental.log"), logging.StreamHandler()],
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


def get_last_run():
    if not os.path.exists(STATE_FILE):
        return None
    with open(STATE_FILE) as f:
        return pd.Timestamp(json.load(f)["last_date"])


def save_last_run(date):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump({"last_date": str(date)}, f)


def main():
    # clean the full file so the median uses all the data, not just new rows
    df = clean_data(pd.read_csv(SOURCE_FILE, dtype=str))
    df = df.dropna(subset=[DATE_COL])

    last_run = get_last_run()
    if last_run is None:
        logging.info("First run - loading everything")
        new_rows = df
    else:
        new_rows = df[df[DATE_COL] > last_run]

    if new_rows.empty:
        logging.info("Nothing new since last run")
        return

    if os.path.exists(OUTPUT_FILE):
        old = pd.read_csv(OUTPUT_FILE, parse_dates=[DATE_COL])
        result = pd.concat([old, new_rows], ignore_index=True)
    else:
        os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
        result = new_rows

    # same id twice = same record, keep the newest one
    result = result.drop_duplicates(subset=[ID_COL], keep="last")
    result.to_csv(OUTPUT_FILE, index=False)

    newest = new_rows[DATE_COL].max()
    save_last_run(newest)
    logging.info(f"Added {len(new_rows)} rows, total now {len(result)}, last date {newest.date()}")


if __name__ == "__main__":
    main()
