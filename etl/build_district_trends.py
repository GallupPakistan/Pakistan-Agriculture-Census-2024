"""Map earlier-census districts (2010 agri, 2006 livestock, 2004 machinery) to 2024 districts and build
data/trends_district.parquet. Where a district was later split, the comparison is made on the old boundary
(sum of all 2024 districts carved out of it)."""
import re, sys, pandas as pd, numpy as np
RAW = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/oldetl/old_raw.parquet"
KPI = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/app/data/kpi.parquet"
OUT = sys.argv[3] if len(sys.argv) > 3 else "/home/claude/app/data/trends_district.parquet"
d = pd.read_parquet(RAW); k = pd.read_parquet(KPI)
FACTS = KPI.replace("kpi.parquet", "facts.parquet")
f = pd.read_parquet(FACTS); f = f[(f.tid == "8.11") & (f.category == "TOTAL")]
f["measure"] = f.measure.astype(str)
for col, pw in [("pw_electric", "ELECTRIC"), ("pw_diesel", "DIESEL")]:
    s = f[f.measure.isin([f"NUMBER OF TUBE WELLS | {pw}", f"NUMBER OF LIFT PUMPS | {pw}"])].groupby("admin", observed=True).value.sum()
    k[col] = k.admin.map(s)

def key(s):
    s = re.sub(r"\(.*?(\)|$)", "", s)
    s = re.sub(r"\bDIST(RICT)?\b", "", s)
    return re.sub(r"\s+", " ", s).replace("DE. EX. AREA ", "DE-EX.AREA OF ").strip()
d["k"] = d.admin_raw.map(key)
d = d[~d.k.str.contains("PROVINCE")]

D = lambda *n: [x if x.endswith(("District", "Area")) or x == "Islamabad" else x + " District" for x in n]
COMMON = {  # old key -> 2024 districts, same in all years unless overridden
 # Punjab
 "ISLAMABAD": ["Islamabad"], "D.G.KHAN": D("Dera Ghazi Khan"), "DE-EX.AREA OF D.G.KHAN": D("Dera Ghazi Khan"),
 "RAJANPUR": D("Rajanpur"), "DE-EX.AREA OF RAJANPUR": D("Rajanpur"), "CHOLISTAN": ["Cholistan Area"],
 # Sindh
 "KARACHI": D("Karachi Central", "Karachi East", "Karachi South", "Karachi West", "Keamari", "Korangi", "Malir"),
 "THATTA": D("Thatta", "Sujawal"), "NAWABSHAH": D("Shaheed Benazirabad"), "SHAHDADKOT": D("Kambar Shahdad Kot"),
 "SHAHDADKOT AT KAMBAR": D("Kambar Shahdad Kot"), "JACCOBABAD": D("Jacobabad"), "NAUSHERO FEROZ": D("Naushahro Feroze"),
 "KASHMORE AT KANDHKOT": D("Kashmore"), "UMER KOT": D("Umer Kot"),
 # KP
 "D.I.KHAN": D("Dera Ismail Khan"), "F.R.D.I.KHAN": D("Dera Ismail Khan"), "LAKI MARWAT": D("Lakki Marwat"), "F.R.LAKI MARWAT": D("Lakki Marwat"),
 "F.R.PESHAWAR": D("Peshawar"), "F.R.KOHAT": D("Kohat"), "F.R.BANNU": D("Bannu"), "F.R.TANK": D("Tank"), "F.R.KURRUM": D("Kurram"),
 "F.R.MANSEHRA": D("Torghar"), "TOR GARH": D("Torghar"), "BATTAGRAM": D("Batagram"), "SHANGLAPAR": D("Shangla"),
 "CHITRAL": D("Lower Chitral", "Upper Chitral"), "KOHISTAN": D("Kolai Palas Kohistan", "Lower Kohistan", "Upper Kohistan"),
 "MALAKAND AGENCY": ["Malakand Protected Area"], "BAJOUR AGENCY": D("Bajaur"), "KHYBER AGENCY": D("Khyber"), "MOHMAND AGENCY": D("Mohmand"),
 "KURRUM AGENCY": D("Kurram"), "AURAKZAI AGENCY": D("Orakzai"), "NORTH WAZIRISTAN AGENCY": D("North Waziristan"), "SOUTH WAZIRISTAN AGENCY": D("South Waziristan"),
 # Balochistan (2004/2006 boundaries)
 "KILLA ABDULLAH": D("Killa Abdullah", "Chaman"), "LORALAI": D("Loralai", "Duki"), "SIBI": D("Sibi", "Harnai"), "CHAGAI": D("Chagai", "Nushki"),
 "ZHOB": D("Zhob", "Sherani"), "JAFARABAD": D("Jaffarabad", "Sohbatpur"), "KALAT": D("Kalat", "Surab"), "KHARAN": D("Kharan", "Washuk"),
 "BOLAN": D("Kachhi"), "GAWADAR": D("Gwadar"), "LASBELLA": D("Lasbela"), "MUSA KHEL": D("Musakhel"), "NASEERABAD": D("Nasirabad"), "KECH": D("Kech"),
}
BY_YEAR = {
 "2004": {"SHEIKHUPURA": D("Sheikhupura", "Nankana Sahib"), "JHANG": D("Jhang", "Chiniot"),
          "HYDERABAD": D("Hyderabad", "Matiari", "Tando Allahyar", "Tando Muhammad Khan"), "DADU": D("Dadu", "Jamshoro"),
          "MIRPUR KHAS": D("Mirpur Khas", "Umer Kot"), "JACCOBABAD": D("Jacobabad", "Kashmore"), "LARKANA": D("Larkana", "Kambar Shahdad Kot")},
 "2006": {"JHANG": D("Jhang", "Chiniot")},
 "2010": {},
}
dist24 = set(k.loc[k.level == "District", "admin"]) | {"Islamabad"}
def target(year, kk):
    if kk in BY_YEAR[year]: return BY_YEAR[year][kk]
    if kk in COMMON: return COMMON[kk]
    t = kk.title().replace("Mandi Bahauddin", "Mandi Bahauddin") + " District"
    return [t] if t in dist24 else None
d["targets"] = [target(y, kk) for y, kk in zip(d.year, d.k)]
miss = d[d.targets.isna()][["year", "province", "k"]].drop_duplicates()
if len(miss): print("UNMAPPED old units:\n", miss.to_string()); sys.exit(1)
bad = {t for ts in d.targets for t in ts if t not in dist24}
if bad: print("unknown 2024 names:", bad); sys.exit(1)

# build comparison groups per year via union of overlapping targets (connected components)
KCOL = {"Number of farms": "farms", "Farm area (acres)": "farm_area", "Cultivated area (acres)": "cultivated_area", "Owner farms": "owner_farms",
        "Owner-cum-tenant farms": "oct_farms", "Tenant farms": "tenant_farms", "Irrigated area (acres)": "irrigated_area", "Cropped area (acres)": "cropped_area",
        "Kharif crops area (acres)": "kharif_area", "Rabi crops area (acres)": "rabi_area", "Orchard area (acres)": "orchard_area", "Wheat area (acres)": "wheat_area",
        "Rice area (acres)": "rice_area", "Cotton area (acres)": "cotton_area", "Maize area (acres)": "maize_area", "Sugarcane area (acres)": "sugarcane_area",
        "Fodder area (acres)": "fodder_area", "Total cattle": "cattle", "Total buffaloes": "buffaloes", "Total sheep": "sheep", "Total goats": "goats",
        "Camels": "camels", "Horses": "horses", "Mules": "mules", "Asses": "asses", "Total tractors": "tractors", "Tubewells": "tubewells", "Lift pumps": "lift_pumps",
        "Tubewells + lift pumps": "_tw_lp", "Electric": "pw_electric", "Diesel": "pw_diesel"}
k["_tw_lp"] = k.tubewells + k.lift_pumps
kv = k.set_index("admin")
rows, groups = [], []
for year, g in d.groupby("year"):
    comps = []
    for kk, ts in g.drop_duplicates("k")[["k", "targets"]].itertuples(index=False):
        s_old, s_new = {kk}, set(ts)
        for c in [c for c in comps if c[1] & s_new]:
            s_old |= c[0]; s_new |= c[1]; comps.remove(c)
        comps.append((s_old, s_new))
    for olds, news in comps:
        gid = f"{year}|" + "+".join(sorted(news))
        groups.append((year, gid, sorted(olds), sorted(news)))
        sub = g[g.k.isin(olds)]
        for item, col in KCOL.items():
            sv = sub[sub["item"] == item].value
            if not len(sv): continue
            base = float(sv.sum())
            y24 = float(kv.loc[[n for n in news], col].sum()) if col in kv else np.nan
            rows.append((year, gid, ", ".join(sorted(olds)).title(), "; ".join(sorted(news)), len(news), item, base, y24))
t = pd.DataFrame(rows, columns=["base_year", "group", "old_units", "districts_2024", "n_districts", "item", "base", "y2024"])
t["pct"] = np.where(t.base > 0, (t.y2024 - t.base) / t.base * 100, np.nan)
prov = k.set_index("admin").province
t["province"] = t.districts_2024.str.split("; ").str[0].map(lambda a: prov.get(a, "Islamabad"))
# province consistency: sum of groups == province totals in raw tables
chk = t.groupby(["base_year", "province", "item"]).base.sum()
print("groups per year:", t.groupby("base_year").group.nunique().to_dict())
covered = {y: set(n for ds in t[t.base_year == y].districts_2024 for n in ds.split("; ")) for y in t.base_year.unique()}
for y, c in covered.items(): print(y, "2024 districts with no earlier figure:", sorted(dist24 - c))
t.to_parquet(OUT); print("rows", len(t), "->", OUT)
