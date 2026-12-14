# Data Cleaning Pipeline

Python script to clean messy CSV files automatically.
It picks up every CSV in `data/input/`, cleans it, saves the result to
`data/output/` and moves the original to `data/archive/` so it isn't
processed twice.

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
python batch_clean.py
```
To test it, copy the files from `sample_data/` into `data/input/` first.
Logs are saved in `logs/batch.log`.

## Results on sample data
Each of the 3 sample files went from 29 rows to 25 rows after removing
duplicates and empty rows.

## Next steps
- incremental loading (only process new rows)
- fix capitalisation in name and city columns
- schedule it to run automatically
