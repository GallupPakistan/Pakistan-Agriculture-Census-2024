"""Auto-generated headline findings for any area (used by the Key Findings page and the PDF)."""
import pandas as pd, numpy as np
from lib import load, row, short, fmt, pct, irrigation_sources, parent_of, children, load_trends, trend_table, BIG_CHANGE

SPECIES = {"cattle": "cattle", "buffaloes": "buffaloes", "goats": "goats", "sheep": "sheep", "camels": "camels", "asses": "asses"}
CROPN = ["wheat", "rice", "cotton", "sugarcane", "maize", "fodder", "vegetables", "orchards", "oilseeds", "pulses", "jowar_bajra"]

def cmp(v, ref, unit="%", higher="higher", lower="lower"):
    if ref is None or pd.isna(ref) or pd.isna(v): return ""
    if abs(v - ref) < 0.05 * max(abs(ref), 1e-9): return f" — about the same as {{ref_name}} ({ref:.1f}{unit})"
    return f" — {higher if v > ref else lower} than {{ref_name}} ({ref:.1f}{unit})"

def build(sel):
    facts, kpi, adm, geo = load()
    a = sel["area"]; r = row(kpi, a); pk = row(kpi, "Pakistan")
    par = parent_of(sel); p = row(kpi, par) if par else None
    ref = p if p is not None else None
    ref_name = short(par) if par else ""
    name = "Pakistan" if a == "Pakistan" else short(a)
    out = []
    def add(icon, title, text): out.append((icon, title, text.replace("{ref_name}", ref_name)))
    # 1 scale
    if a == "Pakistan":
        add("🏡", "Scale", f"Pakistan has <b>{fmt(r.farms)}</b> farms operating <b>{fmt(r.farm_area)}</b> acres, of which <b>{fmt(r.cultivated_area)}</b> acres are cultivated.")
    else:
        add("🏡", "Scale", f"{name} has <b>{fmt(r.farms)}</b> farms on <b>{fmt(r.farm_area)}</b> acres — <b>{r.farms / pk.farms * 100:.1f}%</b> of Pakistan's farms and <b>{r.farm_area / pk.farm_area * 100:.1f}%</b> of its farm area.")
    # 1b change since previous census (PBS summary for Pakistan/provinces; earlier district reports elsewhere)
    dt, dnotes, src = trend_table(sel["level"], a, sel.get("province"))
    if len(dt):
        tt = dt.set_index("item")
        sg = lambda v: f"{'+' if v >= 0 else ''}{v:.0f}%" + (" ⚠" if src == "district" and not (BIG_CHANGE[0] <= v <= BIG_CHANGE[1]) else "")
        parts = []
        for yr, items in [(2010, [("farms", "Number of farms"), ("cultivated area", "Cultivated area (acres)"), ("wheat area", "Wheat area (acres)"), ("cotton area", "Cotton area (acres)")]),
                          (2006, [("cattle", "Total cattle"), ("goats", "Total goats")]), (2004, [("tractors", "Total tractors")])]:
            got = [f"{lab} <b>{sg(tt.loc[i, 'pct'])}</b>" for lab, i in items if i in tt.index and pd.notna(tt.loc[i, "pct"]) and int(tt.loc[i, "base_year"]) == yr]
            if got: parts.append(f"since {yr}: " + ", ".join(got))
        if parts:
            txt = "Change " + "; ".join(parts) + "."
            old_b = [n for n in dnotes if "old boundary" in n]
            if old_b: txt += " Compared on the old district boundary (" + old_b[0].split("which is now ")[1].split(" —")[0] + ")."
            if "⚠" in txt: txt += " ⚠ = unusually large change; earlier censuses were sample-based, so check before quoting."
            add("📈", "Change since the last census", txt)
    # 2 smallholders / inequality
    t = (f"<b>{r.small_farm_pct:.0f}%</b> of farms are smaller than 5 acres but hold only <b>{r.small_farm_area_pct:.0f}%</b> of farm area, "
         f"while farms of 25 acres and more (<b>{r.large_farm_pct:.1f}%</b> of farms) hold <b>{r.large_farm_area_pct:.0f}%</b>. Average farm size is <b>{r.avg_farm_size:.1f} acres</b>.")
    if ref is not None and pd.notna(r.gini): t += f" Land-inequality index (Gini) {r.gini:.2f} vs {ref.gini:.2f} in {ref_name}."
    add("⚖️", "Small farms, unequal land", t)
    # 3 irrigation
    S = irrigation_sources()
    if a in S.index and S.loc[a].sum() > 0:
        s = S.loc[a].dropna(); top = s.idxmax(); share = s.max() / s.sum() * 100
        add("💧", "Irrigation", f"<b>{pct(r.irrigated_pct, 0)}</b> of cultivated area is actually irrigated" + (cmp(r.irrigated_pct, ref.irrigated_pct) if ref is not None else "") +
            f". The main source is <b>{top.lower()}</b> ({share:.0f}% of irrigated area).")
    # 4 crops
    shares = {c: r.get("share_" + c) for c in CROPN if pd.notna(r.get("share_" + c))}
    if shares:
        srt = sorted(shares.items(), key=lambda kv: -kv[1])
        nm = lambda c: c.replace("_", "/").title()
        add("🌾", "What is grown", f"<b>{nm(srt[0][0])}</b> takes <b>{srt[0][1]:.0f}%</b> of cropped area, followed by {nm(srt[1][0]).lower()} ({srt[1][1]:.0f}%) and {nm(srt[2][0]).lower()} ({srt[2][1]:.0f}%). "
            f"Cropping intensity is <b>{r.cropping_intensity:.0f}%</b> — on average land carries {r.cropping_intensity / 100:.1f} crops a year.")
    # 4b fruits
    f4 = facts[(facts.tid == "6.4") & (facts.admin == a) & (facts.measure == "NUMBER OF FRUIT TREES | TOTAL")]
    f4 = f4[~f4.category.isin(["GRAPES", "BANANA"])].dropna(subset=["value"])
    if len(f4) and f4.value.sum() > 0:
        f4 = f4.sort_values("value", ascending=False); tot = f4.value.sum()
        nm = lambda c: str(c).title().replace("Kino/Fruiter", "kinnow").lower()
        add("🍊", "Fruits & orchards", f"<b>{fmt(r.orchard_area)}</b> acres of orchards and <b>{fmt(tot)}</b> fruit trees. The leading fruits are <b>{nm(f4.category.iloc[0])}</b> ({f4.value.iloc[0] / tot * 100:.0f}% of trees)"
            + (f", {nm(f4.category.iloc[1])} ({f4.value.iloc[1] / tot * 100:.0f}%) and {nm(f4.category.iloc[2])} ({f4.value.iloc[2] / tot * 100:.0f}%)." if len(f4) > 2 else "."))
    # 5 livestock
    sp = {k: r[k] for k in SPECIES if pd.notna(r[k])}
    if sp and r.livestock_total > 0:
        big = max(sp, key=sp.get)
        t = f"<b>{fmt(r.livestock_total)}</b> animals; <b>{big}</b> are the largest herd ({sp[big] / r.livestock_total * 100:.0f}%). "
        t += f"There are <b>{r.large_animals_per_100ac:.0f}</b> cattle and buffaloes per 100 cultivated acres" + (cmp(r.large_animals_per_100ac, ref.large_animals_per_100ac, "") if ref is not None else "") + "."
        add("🐄", "Livestock", t)
    # 6 mechanisation
    add("🚜", "Mechanisation", f"<b>{fmt(r.tractors)}</b> tractors — <b>{r.tractors_per_1000_acres:.1f}</b> per 1,000 cultivated acres" +
        (cmp(r.tractors_per_1000_acres, ref.tractors_per_1000_acres, "") if ref is not None else "") + f"; {r.tractors_per_100_farms:.1f} tractors per 100 farms.")
    # 7 solar + groundwater
    if r.tubewells and r.tubewells > 0:
        t = f"<b>{pct(r.solar_tw_pct, 0)}</b> of {fmt(r.tubewells)} tubewells run on solar power" + (cmp(r.solar_tw_pct, ref.solar_tw_pct) if ref is not None else "") + ". "
        if pd.notna(r.deep_tw_pct): t += f"<b>{r.deep_tw_pct:.0f}%</b> were installed where the water table was deeper than 150 feet — a sign of groundwater stress."
        add("☀️", "Solar pumps and groundwater", t)
    # 8 women & tenure
    add("👩‍🌾", "Who farms", f"Only <b>{pct(r.female_farm_pct)}</b> of farms are operated by women. <b>{r.owner_pct:.0f}%</b> are owner-operated and <b>{r.tenant_pct:.0f}%</b> are tenant farms; "
        f"<b>{r.fragmented_pct:.0f}%</b> of farms are split into two or more separate pieces.")
    # rank within parent
    if sel["level"] in ("District", "Province"):
        peers = kpi[(kpi.level == sel["level"]) & ((kpi.province == sel["province"]) if sel["level"] == "District" else True)]
        if sel["level"] == "Province": peers = peers[peers.admin != "Islamabad"]
        rk = lambda c: int(peers[c].rank(ascending=False, method="min")[peers.admin == a].iloc[0]) if a in set(peers.admin) and pd.notna(r[c]) else None
        n = len(peers); scope = ref_name if sel["level"] == "District" else "Pakistan"
        add("🏅", "Ranking", f"Among {n} {'districts of ' + scope if sel['level'] == 'District' else 'provinces'}: #{rk('farms')} in farms, #{rk('cultivated_area')} in cultivated area, "
            f"#{rk('wheat_area')} in wheat, #{rk('livestock_total')} in livestock and #{rk('tractors')} in tractors.")
    return out

def leaders(sel):
    facts, kpi, adm, geo = load()
    d = kpi[kpi.level == "District"]
    if sel["province"]: d = d[d.province == sel["province"]]
    if sel["division"]: d = d[d.division == sel["division"]]
    if len(d) < 3: return []
    L = [("🌾", "Largest wheat area", "wheat_area", fmt, " acres"), ("🍚", "Largest rice area", "rice_area", fmt, " acres"), ("☁️", "Largest cotton area", "cotton_area", fmt, " acres"),
         ("🐄", "Most livestock", "livestock_total", fmt, " animals"), ("🚜", "Highest tractor density", "tractors_per_1000_acres", lambda v: f"{v:.1f}", " per 1,000 ac"),
         ("💧", "Most irrigated", "irrigated_pct", lambda v: f"{v:.0f}%", " of cultivated"), ("☀️", "Highest solar share", "solar_tw_pct", lambda v: f"{v:.0f}%", " of tubewells"),
         ("📐", "Largest average farm", "avg_farm_size", lambda v: f"{v:.1f}", " acres")]
    out = []
    for ic, t, c, f, u in L:
        x = d.dropna(subset=[c])
        if x.empty or x[c].max() <= 0: continue
        b = x.loc[x[c].idxmax()]
        out.append((ic, t, short(b.admin), f(b[c]) + u))
    return out
