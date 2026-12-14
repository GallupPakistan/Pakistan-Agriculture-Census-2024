import re, pandas as pd
FILES = {'Pakistan': 'pakistan.txt', 'Punjab': 'punjab.txt', 'Sindh': 'sindh.txt', 'Khyber Pakhtunkhwa': 'kp.txt', 'Balochistan': 'balochistan.txt'}
LAND = [("Farms", "Number of farms"), ("Farms", "Farm area (acres)"), ("Farms", "Average farm size (acres)"),
        ("Tenure", "Owner farms"), ("Tenure", "Owner-cum-tenant farms"), ("Tenure", "Tenant farms"),
        ("Tenure", "Owner farm area (acres)"), ("Tenure", "Owner-cum-tenant farm area (acres)"), ("Tenure", "Tenant farm area (acres)"),
        ("Farms", "Fragmented farms"), ("Farms", "Avg. fragments per fragmented farm"), ("Tenure", "Owner-operated area (acres)"), ("Tenure", "Tenant-operated area (acres)"),
        ("Land use", "Cultivated area (acres)"), ("Land use", "Uncultivated area (acres)"), ("Land use", "Cropped area (acres)"),
        ("Land use", "Kharif crops area (acres)"), ("Land use", "Rabi crops area (acres)"), ("Crops", "Orchard area (acres)"),
        ("Crops", "Wheat area (acres)"), ("Crops", "Rice area (acres)"), ("Crops", "Cotton area (acres)"), ("Crops", "Sugarcane area (acres)"),
        ("Crops", "Maize area (acres)"), ("Crops", "Fodder area (acres)"), ("Land use", "Land use intensity (%)"), ("Land use", "Cropping intensity (%)")]
LIVE = [("Cattle", "Total cattle"), ("Cattle", "Bullocks (3 yrs+)"), ("Cattle", "Cows (3 yrs+)"), ("Cattle", "In-milk cows"), ("Cattle", "Cattle youngstock (<3 yrs)"),
        ("Cattle", "Cattle youngstock – male"), ("Cattle", "Cattle youngstock – female"),
        ("Buffaloes", "Total buffaloes"), ("Buffaloes", "Male buffaloes (3 yrs+)"), ("Buffaloes", "Female buffaloes (3 yrs+)"), ("Buffaloes", "In-milk buffaloes"),
        ("Buffaloes", "Buffalo youngstock (<3 yrs)"), ("Buffaloes", "Buffalo youngstock – male"), ("Buffaloes", "Buffalo youngstock – female"),
        ("Sheep", "Total sheep"), ("Sheep", "Male sheep (1 yr+)"), ("Sheep", "Female sheep (1 yr+)"), ("Sheep", "Sheep youngstock (<1 yr)"),
        ("Goats", "Total goats"), ("Goats", "Male goats (1 yr+)"), ("Goats", "Female goats (1 yr+)"), ("Goats", "Goat youngstock (<1 yr)"),
        ("Draught animals", "Camels"), ("Draught animals", "Horses"), ("Draught animals", "Mules"), ("Draught animals", "Asses")]
MACH = [("Tractors", "Total tractors"), ("Tractors by make", "Massey Ferguson"), ("Tractors by make", "New Holland"), ("Tractors by make", "Fiat"),
        ("Tractors by make", "Ford"), ("Tractors by make", "IMT"), ("Tractors by make", "Belarus"), ("Tractors by make", "Other makes"),
        ("Implements owned", "Cultivators"), ("Implements owned", "Mould board ploughs"), ("Implements owned", "Disk ploughs"), ("Implements owned", "Chisel ploughs"),
        ("Implements owned", "Rotavators"), ("Implements owned", "Disk harrows"), ("Implements owned", "Ridgers"),
        ("Tubewells & lift pumps", "Tubewells + lift pumps"), ("Power source", "Electric"), ("Power source", "Diesel"), ("Power source", "Solar"),
        ("Power source", "Petrol"), ("Power source", "Other power"), ("Tubewells & lift pumps", "Tubewells"), ("Tubewell type", "Centrifugal"),
        ("Tubewell type", "Turbine"), ("Tubewell type", "Well with pump"), ("Tubewell type", "Submersible pump"), ("Tubewells & lift pumps", "Lift pumps")]
TOK = r'(-|-?[\d,]+(?:\.\d+)?)'
rows = []
for area, fn in FILES.items():
    L = open(fn).read().split('\n')
    start = next(i for i, l in enumerate(L) if 'AT A GLANCE' in l and any('Important Agricultural Census Item' in x for x in L[i:i + 12]))
    end = next(i for i in range(start, len(L)) if 'MAP OF PAKISTAN' in L[i])
    sec = None; prev = None; got = {'L': [], 'V': [], 'M': []}
    for l in L[start:end]:
        if 'Important Agricultural Census Item' in l: sec = 'L'; continue
        if 'Type of Animal' in l: sec = 'V'; continue
        if 'Major Agricultural Machinery Items' in l: sec = 'M'; continue
        if not sec: continue
        if not re.search(r'[\d-]\s*$', l):
            if l.strip(): prev = l
            continue
        m = re.search(r'((?:\s+' + TOK + r')+)\s*$', l)
        if not m: continue
        lab = l[:m.start()].strip()
        if not lab and prev and 'Average Number of Fragments' in prev: lab = prev.strip()
        if l.strip(): prev = l
        if not lab or re.fullmatch(r'[\d\s]+', lab) or 'Census' in l or 'Variation' in l: continue
        toks = m.group(1).split()
        if len(toks) < 2: continue
        v = [None if t == '-' else float(t.replace(',', '')) for t in toks]
        got[sec].append((lab, v[0], v[1], v[2] if len(v) > 2 else None))
    for key, canon, by in [('L', LAND, 2010), ('V', LIVE, 2006), ('M', MACH, 2004)]:
        g = got[key]
        assert len(g) == len(canon), (area, key, len(g), [x[0] for x in g])
        for (grp, name), (lab, b, n, var) in zip(canon, g):
            rows.append(dict(area=area, section={'L': 'Land & crops', 'V': 'Livestock', 'M': 'Machinery'}[key], group=grp, item=name,
                             base_year=by, base=b, y2024=n, pbs_pct=var, pdf_label=lab))
df = pd.DataFrame(rows)
df['pct'] = (df.y2024 / df.base - 1) * 100
df.to_csv('trend_glance.csv', index=False)
print(df.groupby(['area', 'section']).size().unstack())
# check: our % vs PBS % (detects parse misalignment)
chk = df.dropna(subset=['pbs_pct', 'pct']); bad = chk[(chk.pct - chk.pbs_pct).abs() > 1.5]
print('pct mismatches', len(bad)); print(bad[['area', 'item', 'base', 'y2024', 'pbs_pct', 'pct', 'pdf_label']].to_string())
