# Cafe Sales Data Cleaning (Python, Pandas)

Cleaned a messy 10,000-row cafe sales dataset into an analysis-ready file, using business rules to recover missing values instead of simply deleting rows.

![Before vs After](images/before_after.png)

## Problem
The raw data had:
- Placeholder values (`ERROR`, `UNKNOWN`) mixed into every column except Transaction ID
- Numbers and dates stored as text
- Missing items, quantities, prices and totals
- 32% missing payment methods and 40% missing locations

## Approach
1. **Standardize invalid values:** converted `ERROR`, `UNKNOWN` and blanks to `NaN`
2. **Fix data types:** numeric and date columns
3. **Recover price from item:** each item has one fixed price (verified with a crosstab)
4. **Recover numbers with Total = Quantity × Price:** any two values give the third
5. **Recover item from price:** only for prices that belong to a single item
6. **Handle the rest:**
   - Item, Payment Method, Location → `Unknown` (amounts are valid, so rows are kept)
   - Rows with no reliable amount → dropped
   - Missing dates → kept and documented
7. **Validate** the final dataset

## Results
| | Before | After |
|---|---|---|
| Rows | 10,000 | 9974|
| Missing Item | 969 | 489 recovered, 480 labeled `Unknown` |
| Missing Quantity / Price / Total | 479 / 533 / 502 | 0 |
| Rows passing Total = Quantity × Price | n/a | 100% |

489 of 969 missing items (50%) were recovered from price.

## Project structure
```
cafe-sales-data-cleaning/
├── data/
│   ├── raw/          # original file (download from Kaggle)
│   └── clean/        # cleaned output
├── notebooks/cafe_cleaning.ipynb   # step-by-step analysis
├── src/clean_cafe.py               # reusable cleaning script
├── images/before_after.png
├── requirements.txt
└── README.md
```

## How to run
```bash
pip install -r requirements.txt

# Download dirty_cafe_sales.csv from Kaggle into data/raw/
python src/clean_cafe.py

# Or clean a new file with the same rules
python src/clean_cafe.py --input data/raw/new_file.csv --output data/clean/new_clean.csv
```

## Dataset
[Cafe Sales – Dirty Data for Cleaning Training](https://www.kaggle.com/datasets/ahmedmohamed2003/cafe-sales-dirty-data-for-cleaning-training) (Kaggle)

## Author
**Prakas Shrestha** — Data Scientist
Python · Pandas · SQL · ETL · n8n · KNIME
[Portfolio](https://www.prakas-shrestha.com.np) · Upwork
