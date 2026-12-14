# Data Cleaning Pipeline

Python scripts to clean messy CSV data automatically. There are two versions:

- **batch_clean.py** – cleans every CSV in `data/input/`, saves the cleaned
  files to `data/output/` and moves the originals to `data/archive/` so
  they aren't processed twice
- **incremental_clean.py** – only processes rows added since the last run,
  using the last processed date as a bookmark (`state/last_run.json`)

## What the cleaning does
- standardises column names
- trims extra spaces
- treats values like "N/A", "null" and "-" as missing
- removes empty rows/columns and duplicates
- converts date and number columns (handles commas and € / $ / £)
- fills missing numbers with the median and missing text with "Unknown"

## How to run
```
pip install -r requirements.txt
```

**Batch:** copy the `store_sales_*.csv` files from `sample_data/` into
`data/input/`, then run:
```
python batch_clean.py
```

**Incremental:** copy `sales.csv` from `sample_data/` into `data/source/`, then:
1. `python incremental_clean.py` – first run loads everything (29 rows)
2. run it again – "Nothing new since last run"
3. add the rows from `sample_data/sales_new_rows.csv` to the end of
   `data/source/sales.csv` and run again – only the 11 new rows are added

The new rows include an updated version of order ORD-1001. The script
keeps only the latest version, because duplicates are removed by order ID.

Logs are saved in the `logs/` folder.

## Using your own data
For the incremental script, change `DATE_COL` and `ID_COL` at the top of
the file to match your dataset.

## Next steps
- fix capitalisation in name and city columns
- schedule the scripts to run automatically
