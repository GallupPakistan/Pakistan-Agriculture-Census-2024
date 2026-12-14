import pandas as pd, numpy as np, re
from parse_old import parse_blocktable, parse_rowtable
import sys
O = (sys.argv[1].rstrip("/") + "/") if len(sys.argv) > 1 else "/home/claude/old/"   # folder with the pdftotext output of the earlier PBS reports
rows = []
AG = {"1.1": [("Number of farms", 0), ("Farm area (acres)", 2), ("Cultivated area (acres)", 4)],
      "1.2": [("Owner farms", 1), ("Owner-cum-tenant farms", 2), ("Tenant farms", 3)],
      "4.2": [("Irrigated area (acres)", 1)],
      "6.1": [("Cropped area (acres)", 0), ("Kharif crops area (acres)", 1), ("Rabi crops area (acres)", 3), ("Orchard area (acres)", 5)],
      "6.11": [("Wheat area (acres)", 3)], "6.12": [("Rice area (acres)", 1)], "6.13": [("Cotton area (acres)", 3)],
      "6.14": [("Maize area (acres)", 3)], "6.15": [("Sugarcane area (acres)", 3)], "6.19": [("Fodder area (acres)", 5)]}
for prov, f in [("Punjab", "Punjab"), ("Sindh", "Sindh"), ("Khyber Pakhtunkhwa", "KP")]:
    for tno, its in AG.items():
        for adm, v in parse_blocktable(f"{O}Agricultural Census 2010/{f} Tables (districts).txt", tno):
            for item, i in its:
                rows.append(("2010", prov, adm, item, v[i] if i < len(v) else np.nan, f"AC2010 T{tno}"))
LS = ["Total cattle", "Total buffaloes", "Total sheep", "Total goats", "Camels", "Horses", "Mules", "Asses"]
for prov, f in [("Punjab", "Punjab"), ("Sindh", "Sindh"), ("Khyber Pakhtunkhwa", "KP-NWFP"), ("Balochistan", "Balochistan")]:
    for adm, v in parse_rowtable(f"{O}Livestock Census 2006/{f} (districts).txt", "1", start_pat=r"^\s*TABLE\s+(\d+)\.\s"):
        for i, item in enumerate(LS):
            rows.append(("2006", prov, adm, item, v[i], "LC2006 T1"))
for prov, f in [("Punjab", "Punjab"), ("Sindh", "Sindh"), ("Khyber Pakhtunkhwa", "KP-NWFP"), ("Balochistan", "Balochistan")]:
    p = f"{O}Machinery Census 2004/{f} (districts).txt"
    for adm, v in parse_rowtable(p, "1", start_pat=r"^\s*TABLE NO\s+(\d+)\.\s"):
        rows.append(("2004", prov, adm, "Total tractors", v[0], "AMC2004 T1"))
    for adm, v in parse_rowtable(p, "49", start_pat=r"^\s*TABLE NO\s+(\d+)\.\s"):
        if len(v) >= 13:
            rows.append(("2004", prov, adm, "Tubewells", v[1] + v[4], "AMC2004 T49"))
            rows.append(("2004", prov, adm, "Lift pumps", v[7] + v[10], "AMC2004 T49"))
            rows.append(("2004", prov, adm, "Tubewells + lift pumps", v[0], "AMC2004 T49"))
            rows.append(("2004", prov, adm, "Electric", v[2] + v[5] + v[8] + v[11], "AMC2004 T49"))
            rows.append(("2004", prov, adm, "Diesel", v[3] + v[6] + v[9] + v[12], "AMC2004 T49"))
d = pd.DataFrame(rows, columns=["year", "province", "admin_raw", "item", "value", "source"])
d["admin_raw"] = d.admin_raw.str.replace(r"\s+", " ", regex=True).str.strip()
d = d[~d.admin_raw.str.startswith("TABLE")]
# duplicates (same admin parsed on multiple pages) -> keep first, but report conflicts
g = d.groupby(["year", "province", "admin_raw", "item"]).value.agg(["first", "nunique", "count"])
print("conflicting duplicates:", (g["nunique"] > 1).sum())
print(g[g["nunique"] > 1].head(20))
d = d.drop_duplicates(["year", "province", "admin_raw", "item"])
d.to_parquet(sys.argv[2] if len(sys.argv) > 2 else "/home/claude/oldetl/old_raw.parquet")
print(d.groupby(["year", "province"]).admin_raw.nunique())
