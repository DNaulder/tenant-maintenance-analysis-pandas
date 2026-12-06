import pandas as pd

RAW_PATH = "data/raw/Tenant_Maintenance_Request_dummy.xlsx"
MAPPING_PATH = "data/mapping/address_map.csv"


def load_raw(path=RAW_PATH):
    return pd.read_excel(path)


def standardise_addresses(df, mapping_path=MAPPING_PATH):
    df = df.copy()
    df["address_key"] = (
        df["Tenant Address"]
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.replace(r"\.$", "", regex=True)
    )

    mapping = pd.read_csv(mapping_path, encoding="utf-8-sig")
    mapping["address_key"] = mapping["address_key"].str.strip().str.lower()
    mapping["address"] = mapping["address"].str.strip()

    rows_before = len(df)
    df = df.merge(mapping, on="address_key", how="left", validate="many_to_one")

    assert len(df) == rows_before, "Merge changed the row count"
    assert df["address"].notna().all(), "Some addresses are not in the mapping table"
    return df