import pandas as pd, numpy as np
d = pd.read_csv('trend_glance.csv')
d['note'] = ''
# PBS Punjab report repeats the national 2010 figure for these four crops; derive Punjab = Pakistan - other three provinces
fix = ['Cotton area (acres)', 'Sugarcane area (acres)', 'Maize area (acres)', 'Fodder area (acres)']
others = ['Sindh', 'Khyber Pakhtunkhwa', 'Balochistan']
for it in fix:
    pk = d[(d.area == 'Pakistan') & (d['item'] == it)].base.iloc[0]
    o = d[(d.area.isin(others)) & (d['item'] == it)].base.sum()
    q = (d.area == 'Punjab') & (d['item'] == it)
    d.loc[q, 'note'] = f'PBS Punjab report shows the national 2010 figure ({pk:,.0f}); Punjab value derived as Pakistan minus other provinces'
    d.loc[q, 'base'] = pk - o
d['pct'] = (d.y2024 / d.base - 1) * 100
d['change'] = d.y2024 - d.base
d.to_parquet('/home/claude/app/data/trends.parquet', index=False)
# three-point series from Tables 15 and 17 of the national report (1994, 2004, 2024); ICT was part of Punjab in 1994/2004
S = [("Tractors", "Pakistan", 252861, 401663, 986998), ("Tractors", "Khyber Pakhtunkhwa", 14571, 24269, 61113), ("Tractors", "Punjab", 210628, 331905, 777404),
     ("Tractors", "Sindh", 23182, 36245, 85895), ("Tractors", "Balochistan", 4480, 9244, 61368), ("Tractors", "Islamabad", None, None, 1217),
     ("Tubewells & lift pumps", "Pakistan", 454257, 931048, 1832232), ("Tubewells & lift pumps", "Khyber Pakhtunkhwa", 14365, 21524, 61063),
     ("Tubewells & lift pumps", "Punjab", 414188, 837904, 1541999), ("Tubewells & lift pumps", "Sindh", 16236, 50683, 76384),
     ("Tubewells & lift pumps", "Balochistan", 9468, 20937, 151394), ("Tubewells & lift pumps", "Islamabad", None, None, 1392)]
L = pd.DataFrame([dict(item=i, area=a, year=y, value=v) for i, a, *vals in S for y, v in zip([1994, 2004, 2024], vals)])
L.to_parquet('/home/claude/app/data/trends_series.parquet', index=False)
# sanity: provinces add up to Pakistan in the series
for it in L['item'].unique():
    for y in [1994, 2004, 2024]:
        x = L[(L['item'] == it) & (L.year == y)]; pk = x[x.area == 'Pakistan'].value.iloc[0]; s = x[x.area != 'Pakistan'].value.sum()
        print(it, y, pk, s, 'OK' if abs(pk - s) < 2 else 'DIFF')
print(d[d.note != ''][['area', 'item', 'base', 'y2024', 'pct']])
