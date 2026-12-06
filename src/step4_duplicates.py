from cleaning import load_raw, standardise_addresses

df = standardise_addresses(load_raw())

cols = ["address", "Issue Category", "Description", "Date Noticed"]
dupes = df[df.duplicated(subset=cols, keep=False)].sort_values(["address", "Date Noticed"])
print(len(dupes))
print(dupes[["Id", "Start time", "address", "Issue Category", "Description", "Date Noticed"]])