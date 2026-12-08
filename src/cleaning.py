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

def remove_duplicate_submissions(df):
    keys = ["address", "Issue Category", "Description", "Date Noticed"]
    df = df.sort_values("Start time").copy()
    is_dup = df.duplicated(subset=keys, keep="first")
    removed = df[is_dup]
    cleaned = df[~is_dup].sort_values("Id").reset_index(drop=True)
    assert len(cleaned) + len(removed) == len(df)
    return cleaned, removed


def fill_missing_dates(df):
    df = df.copy()
    df["date_noticed_filled"] = df["Date Noticed"].isna()
    df["Date Noticed"] = df["Date Noticed"].fillna(df["Start time"].dt.normalize())
    return df


def add_days_to_resolve(df):
    df = df.copy()
    df["days_to_resolve"] = (df["Date Resolved"] - df["Date Noticed"]).dt.days
    assert (df["days_to_resolve"].dropna() >= 0).all(), "Negative days to resolve"
    return df