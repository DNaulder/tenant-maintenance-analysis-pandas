import pandas as pd
df = pd.read_excel("data/raw/Tenant_Maintenance_Request_dummy.xlsx")

df["address_key"] = (
    df["Tenant Address"]
    .str.strip()
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
    .str.replace(r"\.$", "", regex=True)
)

mapping = pd.read_csv("data/mapping/address_map.csv", encoding="utf-8-sig")
mapping["address_key"] = mapping["address_key"].str.strip().str.lower()
mapping["address"] = mapping["address"].str.strip()

df = df.merge(mapping, on="address_key", how="left")

unmatched = df.loc[df["address"].isna(), "address_key"].unique()
print("Unmatched keys:", [repr(k) for k in unmatched])
print("Mapping keys:", [repr(k) for k in mapping["address_key"]])

assert df["address"].notna().all(), "Some addresses are not in the mapping table"
print(df["address"].value_counts())