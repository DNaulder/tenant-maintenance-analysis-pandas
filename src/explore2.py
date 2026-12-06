import pandas as pd

df = pd.read_excel("data/raw/Tenant_Maintenance_Request_dummy.xlsx")

# Category counts
print(df["Tenant Address"].value_counts().sort_index())
print(df["Issue Category"].value_counts(dropna=False))
print(df["Urgency"].value_counts(dropna=False))
print(df["Status"].value_counts(dropna=False))

# Are the missing resolved dates just unresolved requests?
print(df[df["Date Resolved"].isna()][["Id", "Status", "Date Noticed", "Cost (NZD)"]])

# Rows missing Date Noticed
print(df[df["Date Noticed"].isna()][["Id", "Start time", "Tenant Address"]])

# Date sanity check: resolved before noticed?
print((df["Date Resolved"] < df["Date Noticed"]).sum())