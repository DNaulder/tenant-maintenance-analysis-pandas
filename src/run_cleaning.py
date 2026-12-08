import os
from cleaning import (
    load_raw, standardise_addresses, remove_duplicate_submissions,
    fill_missing_dates, add_days_to_resolve,
)

raw = load_raw()
df = standardise_addresses(raw)
df, removed = remove_duplicate_submissions(df)
df = fill_missing_dates(df)
df = add_days_to_resolve(df)

os.makedirs("data/processed", exist_ok=True)
df.to_csv("data/processed/tenant_maintenance_clean.csv", index=False)
removed.to_csv("data/processed/removed_duplicates.csv", index=False)

print("Raw rows:", len(raw))
print("Duplicates removed:", len(removed))
print("Clean rows:", len(df))
print("Unresolved:", df["Date Resolved"].isna().sum())
print("Dates filled:", df["date_noticed_filled"].sum())
print("Total cost:", df["Cost (NZD)"].sum())
print("Average days to resolve:", round(df["days_to_resolve"].mean(), 2))
print(df.groupby("address")["days_to_resolve"].mean().round(2))