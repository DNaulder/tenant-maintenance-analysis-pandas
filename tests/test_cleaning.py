import pandas as pd
import pytest
from cleaning import (
    standardise_addresses,
    remove_duplicate_submissions,
    fill_missing_dates,
    add_days_to_resolve,
)


def write_mapping(tmp_path, text):
    p = tmp_path / "map.csv"
    p.write_text(text)
    return p


GOOD_MAP = "address_key,address\n3 bond street,3 Bond Street\n3 bond st,3 Bond Street\n"


def test_address_variants_map_to_one_property(tmp_path):
    df = pd.DataFrame({"Tenant Address": ["3 Bond Street", " 3  BOND ST.", "3 bond st"]})
    out = standardise_addresses(df, mapping_path=write_mapping(tmp_path, GOOD_MAP))
    assert set(out["address"]) == {"3 Bond Street"}


def test_unmapped_address_stops_the_pipeline(tmp_path):
    df = pd.DataFrame({"Tenant Address": ["99 Unknown Road"]})
    with pytest.raises(AssertionError):
        standardise_addresses(df, mapping_path=write_mapping(tmp_path, GOOD_MAP))


def test_duplicate_mapping_key_is_rejected(tmp_path):
    bad_map = "address_key,address\n3 bond st,3 Bond Street\n3 bond st,3 Bond Street\n"
    df = pd.DataFrame({"Tenant Address": ["3 bond st"]})
    with pytest.raises(pd.errors.MergeError):
        standardise_addresses(df, mapping_path=write_mapping(tmp_path, bad_map))


def test_duplicate_submission_keeps_the_first():
    df = pd.DataFrame({
        "Id": [1, 2],
        "Start time": pd.to_datetime(["2026-02-21 07:44:28", "2026-02-21 07:45:28"]),
        "address": ["22 West Close"] * 2,
        "Issue Category": ["Garden"] * 2,
        "Description": ["Gutter full of leaves"] * 2,
        "Date Noticed": pd.to_datetime(["2026-02-21"] * 2),
    })
    cleaned, removed = remove_duplicate_submissions(df)
    assert list(cleaned["Id"]) == [1]
    assert list(removed["Id"]) == [2]


def test_missing_date_noticed_uses_start_time_and_is_flagged():
    df = pd.DataFrame({
        "Start time": pd.to_datetime(["2026-01-05 10:00:00"]),
        "Date Noticed": pd.to_datetime([None]),
    })
    out = fill_missing_dates(df)
    assert out.loc[0, "Date Noticed"] == pd.Timestamp("2026-01-05")
    assert out.loc[0, "date_noticed_filled"]


def test_days_to_resolve_and_unresolved_requests():
    df = pd.DataFrame({
        "Date Noticed": pd.to_datetime(["2026-01-01", "2026-01-02"]),
        "Date Resolved": pd.to_datetime(["2026-01-09", None]),
    })
    out = add_days_to_resolve(df)
    assert out.loc[0, "days_to_resolve"] == 8
    assert pd.isna(out.loc[1, "days_to_resolve"])