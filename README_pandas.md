# Tenant Maintenance Data Cleaning (Python / pandas)

A Python (pandas) version of a data cleaning and analysis project I first built in Power BI and SQL Server. It cleans a messy export of simulated tenant maintenance requests and calculates how long each request took to resolve. It also reconciles its results against the other two versions of the project.

## Why I built it

The same cleaning job in three tools is a good test of whether the results can be trusted. If Power BI, SQL Server and Python all agree, the cleaning rules are doing what I think they are doing. Related projects:

- Power BI: https://github.com/DNaulder/tenant-maintenance-dashboard
- SQL Server: https://github.com/DNaulder/tenant-maintenance-analysis-SQL-server

## The data

The data is **simulated**: 158 maintenance requests across three properties from January to November 2026, collected through a Microsoft Forms survey. It has the problems that hand-typed form data usually has:

- 22 different spellings of three addresses (for example "22 Wset Close", "3 Bond Stret" and "5 N End")
- duplicate submissions from double-clicking the submit button
- missing "Date Noticed" values
- requests that were still open and had no resolved date or cost yet

The raw file is never modified. Cleaned output is written to a separate folder.

## Cleaning steps

1. **Standardise addresses.** Each address is trimmed, lowercased, has repeated spaces collapsed and any trailing full stop removed. It is then matched to one of three properties using a mapping table (`data/mapping/address_map.csv`). The code stops with an error if an address is not in the table, and checks that the merge did not change the row count.
2. **Remove duplicate submissions.** Requests with the same property, category, description and date noticed are treated as duplicates, and the earliest submission is kept. Removed rows are saved to a separate file so nothing disappears without a record.
3. **Fill missing dates.** Where "Date Noticed" is missing, the form's submission date is used instead. A flag column (`date_noticed_filled`) marks every row that was filled, so the assumption is traceable.
4. **Calculate days to resolve.** Days from date noticed to date resolved. Unresolved requests are left blank and excluded from averages. A check stops the code if any value is negative.

## Results

| Measure | Result |
|---|---|
| Raw rows | 158 |
| Duplicate submissions removed | 4 |
| Clean rows | 154 |
| Unresolved requests | 7 |
| Dates filled | 4 |
| Total cost | $42,858 |
| Average days to resolve | 8.14 |

Average days to resolve by property: 22 West Close 7.82, 3 Bond Street 8.23, 5 North End 8.33.

## Reconciliation with the other versions

| Measure | pandas | SQL Server | Power BI |
|---|---|---|---|
| Clean rows | 154 | 154 | 154] |
| Total cost | $42,858 | $42,858 | $42,858 |
| Average days to resolve | 8.14 | 8.14 | 8.14 |
| 22 West Close / 3 Bond Street / 5 North End (days) | 7.82 / 8.23 / 8.33 | 7.82 / 8.23 / 8.33 | 7.82 / 8.23 / 8.33 |

All three versions give identical results for row count, total cost and average days to resolve, overall and by property. The SQL Server average first looked slightly different (8.1) because it was displayed to one decimal place, and showing two decimals confirmed the exact match. This shows that the cleaning rules for addresses, duplicates and filled dates behave the same way in Python, SQL Server and Power BI.

## Tests

Six automated tests (pytest) cover the cleaning rules: address variants map to one property, an unmapped address stops the pipeline, a duplicated mapping key is rejected, duplicate submissions keep the first, missing dates are filled and flagged, and unresolved requests are handled when calculating days to resolve.

## What went wrong along the way

While building the address mapping, a duplicated key in the mapping table caused a merge to multiply 52 rows into 93. The totals no longer added up to 158, which is how I noticed it. I fixed the mapping file, then added `validate="many_to_one"`, a row-count check and a test, so the same mistake would be caught automatically in future.

## Limitations

- The data is simulated, so results say nothing about real properties.
- The duplicate rule ignores the time between submissions. That is safe here, because every duplicate pair was submitted one minute apart, but in real data two genuine reports of the same problem on the same day would be wrongly merged. A time window would be needed.
- Filling a missing date noticed with the submission date is an assumption. It is documented and flagged, but it is still an estimate and could slightly understate days to resolve.
- The address mapping table is manual. A new spelling stops the pipeline until someone adds it.

## How to run

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/run_cleaning.py
python -m pytest
```

Raw data goes in `data/raw/`. Cleaned output is written to `data/processed/`.

## Project structure

```
data/raw/        original export, never edited
data/mapping/    address mapping table
data/processed/  cleaned data and removed duplicates
src/cleaning.py  cleaning functions
src/run_cleaning.py  runs the full pipeline
tests/           pytest tests
```
