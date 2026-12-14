"""Build compact datasets for the dashboard from the cleaned census data."""
import pandas as pd, numpy as np, json, re, shutil
import sys
SRC=sys.argv[1] if len(sys.argv)>1 else 'agri_census_2024_clean.parquet'
c=pd.read_parquet(SRC)
c['tid']=c.table_id.str.replace('Table ','',regex=False)
# one source per admin unit: Pakistan + Islamabad from National file; provinces/divisions/districts from provincial files
prov=c[(c.source!='National tables')&(c.province!='Islamabad')]
nat=c[(c.source=='National tables')&((c.level=='Pakistan')|(c.province=='Islamabad'))]
f=pd.concat([nat,prov],ignore_index=True)
f=f[f.tid!='1.0']
PSHORT={'Punjab':'Punjab','Sindh':'Sindh','Khyber Pakhtunkhwa':'KP','Balochistan':'Balochistan','Islamabad':'Islamabad'}
def key(r):
    if r.level=='Pakistan': return 'Pakistan'
    return r.admin_name
f['admin']=np.where(f.level=='Pakistan','Pakistan',f.admin_name)
f.loc[f.province=='Islamabad','level']='Province'
f['measure']=f.measure.str.replace(chr(92),' / ',regex=False).str.replace(r'\s+',' ',regex=True).str.strip()
f['category']=f.category.str.replace(r'\s+',' ',regex=True).str.strip()
facts=f[['tid','level','province','division','district','admin','category','measure','value','check']].copy()
for col in ['tid','level','province','division','district','admin','category','measure','check']: facts[col]=facts[col].astype('category')
facts.to_parquet('data/facts.parquet',index=False)
adm=facts[['level','province','division','district','admin']].drop_duplicates().astype(str).replace({'None':None,'nan':None})
order={'Pakistan':0,'Province':1,'Division':2,'District':3}; adm['o']=adm.level.map(order)
adm=adm.sort_values(['o','province','division','admin']).drop(columns='o')
adm.to_parquet('data/admin.parquet',index=False)
print(len(facts), adm.level.value_counts().to_dict())
# KPI wide table
def g(t,meas,cat='TOTAL',exact=True):
    x=facts[(facts.tid==t)&(facts.category==cat)]
    x=x[x.measure==meas] if exact else x[x.measure.str.contains(meas,regex=False)]
    s=x.groupby('admin',observed=True).value.first()
    if s.empty: print('EMPTY',t,meas,cat)
    return s
K=pd.DataFrame({
 'farms':g('1.1','NUMBER OF FARMS | TOTAL'),'farm_area':g('1.1','FARM AREA | TOTAL'),'cultivated_area':g('1.1','CULTIVATED AREA | TOTAL'),
 'uncultivated_area':g('3.1','FARM AREA UN-CULTIVATED | TOTAL | UN-CULTIVATED AREA'),
 'owner_farms':g('1.3','NUMBER OF FARMS | OWNER'),'oct_farms':g('1.3','NUMBER OF FARMS | OWNER CUM TENANT'),'tenant_farms':g('1.3','NUMBER OF FARMS | TANENT'),
 'male_farms':g('1.9','NUMBER OF FARMS | MALE'),'female_farms':g('1.9','NUMBER OF FARMS | FEMALE'),
 'fragmented_farms':g('2.1','NUMBER OF FRAGMENTED FARMS | TOTAL'),
 'irrigated_area':g('4.2','CULTIVATED AREA WITH IRRIGATION FACILITIES | ACTUALLY IRRIGATED | TOTAL'),
 'not_irrigated_area':g('4.2','CULTIVATED AREA WITH NO IRRIGATION FACILITY | TOTAL NOT IRRIGATED'),
 'cropped_area':g('6.1','TOTAL CROPPED AREA'),'kharif_area':g('6.1','KHARIF CROPS AREA | TOTAL'),'rabi_area':g('6.1','RABI CROPS AREA | TOTAL'),'orchard_area':g('6.1','ORCHARD AREA | TOTAL'),
 'wheat_area':g('6.9','AREA UNDER WHEAT | TOTAL'),'rice_area':g('6.10','FARMS REPORTING PADDY | ANY VARIETY | AREA'),'cotton_area':g('6.11','AREA UNDER COTTON'),
 'maize_area':g('6.12','AREA UNDER MAIZE | TOTAL'),'sugarcane_area':g('6.13','AREA UNDER SUGARCANE'),'potato_area':g('6.14','AREA UNDER POTATOES | TOTAL'),
 'oilseed_area':g('6.15','AREA UNDER OIL-SEEDS | TOTAL'),'fodder_area':g('6.16','AREA UNDER FODDERS | TOTAL'),'vegetable_area':g('6.17','AREA UNDER VEGETABLES | TOTAL'),
 'tunnel_farms':g('6.19','FARMS REPORTING USE TUNNEL FARMING | NUMBER'),'tunnel_area':g('6.19','AREA PROTECTED BY TENURE FARMING | TOTAL'),
 'cattle':g('7.1','NUMBER OF ANIMALS | CATTLE'),'buffaloes':g('7.1','NUMBER OF ANIMALS | BUFFALOES'),'sheep':g('7.1','NUMBER OF ANIMALS | SHEEP'),'goats':g('7.1','NUMBER OF ANIMALS | GOATS'),
 'camels':g('7.1','NUMBER OF ANIMALS | CAMELS'),'horses':g('7.1','NUMBER OF ANIMALS | HORSES'),'mules':g('7.1','NUMBER OF ANIMALS | MULES'),'asses':g('7.1','NUMBER OF ANIMALS | ASSES'),
 'milch_animals':g('7.9','TOTAL MILCH COWS AND BUFFALOES | NO.OF HH REPORTING | NO.OF ANIMALS'),
 'tractors':g('8.1','ALL TRACTORS'),'tubewells':g('8.11','NUMBER OF TUBE WELLS | TOTAL'),'lift_pumps':g('8.11','NUMBER OF LIFT PUMPS | TOTAL'),
 'tw_electric':g('8.11','NUMBER OF TUBE WELLS | ELECTRIC'),'tw_solar':g('8.11','NUMBER OF TUBE WELLS | SOLAR'),'tw_diesel':g('8.11','NUMBER OF TUBE WELLS | DIESEL'),
})
K['avg_farm_size']=K.farm_area/K.farms
K['cropping_intensity']=K.cropped_area/K.cultivated_area*100
K['irrigated_pct']=K.irrigated_area/K.cultivated_area*100
K['female_farm_pct']=K.female_farms/K.farms*100
K['livestock_total']=K[['cattle','buffaloes','sheep','goats','camels','horses','mules','asses']].sum(axis=1)
K['tractors_per_1000_acres']=K.tractors/K.cultivated_area*1000
K['solar_tw_pct']=K.tw_solar/K.tubewells*100
K=K.reset_index().rename(columns={'index':'admin'}).merge(adm,on='admin',how='left')
K.to_parquet('data/kpi.parquet',index=False)
print(K[K.level.isin(['Pakistan','Province'])][['admin','farms','farm_area','cultivated_area','cropped_area','wheat_area','rice_area','cotton_area','sugarcane_area','maize_area','cattle','tractors','tubewells']].round(0).to_string())
print(K.isna().sum()[K.isna().sum()>0])

# ================= analytical indicators =================
K = pd.read_parquet('data/kpi.parquet')
SIZE_ORDER = ["UNDER 1.0", "1.0 TO UNDER 2.5", "2.5 TO UNDER 5.0", "5.0 TO UNDER 7.5", "7.5 TO UNDER 12.5", "12.5 TO UNDER 25.0", "25.0 TO UNDER 50.0", "50.0 TO UNDER 100.0", "100.0 AND ABOVE"]
s11 = facts[(facts.tid == '1.1') & facts.category.isin(SIZE_ORDER)]
pf = s11[s11.measure == 'NUMBER OF FARMS | TOTAL'].pivot_table(index='admin', columns='category', values='value', aggfunc='first', observed=True).reindex(columns=SIZE_ORDER)
pa = s11[s11.measure == 'FARM AREA | TOTAL'].pivot_table(index='admin', columns='category', values='value', aggfunc='first', observed=True).reindex(columns=SIZE_ORDER)
pf, pa = pf.fillna(0), pa.fillna(0)
def gini(f, a):
    f = np.asarray(f, float); a = np.asarray(a, float)
    if f.sum() <= 0 or a.sum() <= 0: return np.nan
    X = np.concatenate([[0], np.cumsum(f) / f.sum()]); Y = np.concatenate([[0], np.cumsum(a) / a.sum()])
    return 1 - np.sum((X[1:] - X[:-1]) * (Y[1:] + Y[:-1]))
A = pd.DataFrame(index=pf.index)
A['gini'] = [gini(pf.loc[i], pa.loc[i]) for i in pf.index]
A['small_farm_pct'] = pf.iloc[:, :3].sum(axis=1) / pf.sum(axis=1) * 100           # farms < 5 acres
A['small_farm_area_pct'] = pa.iloc[:, :3].sum(axis=1) / pa.sum(axis=1) * 100
A['large_farm_pct'] = pf.iloc[:, 6:].sum(axis=1) / pf.sum(axis=1) * 100            # farms >= 25 acres
A['large_farm_area_pct'] = pa.iloc[:, 6:].sum(axis=1) / pa.sum(axis=1) * 100
# crop shares (% of cropped area, Table 6.5 TOTAL row)
c65 = facts[(facts.tid == '6.5') & (facts.category == 'TOTAL') & facts.measure.str.startswith('CROPS AREA AS PERCENT')]
cs = c65.pivot_table(index='admin', columns='measure', values='value', aggfunc='first', observed=True)
NAMES = {'WHEAT': 'Wheat', 'RICE/ PADDY': 'Rice', 'COTTON': 'Cotton', 'SUGARCANE': 'Sugarcane', 'FODDERS': 'Fodder', 'VEGETABLES': 'Vegetables', 'ORCHARDS': 'Orchards',
         'OILSEEDS': 'Oilseeds', 'PULSES': 'Pulses', 'JAWAR / BAJRA FOR GRAIN': 'Jowar/Bajra', 'BARELY': 'Barley', 'TOBACCO': 'Tobacco', 'OTHER CROPS': 'Other crops'}
cs2 = pd.DataFrame(index=cs.index)
for m in cs.columns:
    k = m.split(' | ', 1)[1]
    if k.startswith('MAIZE'): cs2['Maize'] = cs2.get('Maize', 0) + cs[m].fillna(0)
    else: cs2[NAMES.get(k, k.title())] = cs[m]
for c in cs2.columns: A['share_' + c.lower().replace('/', '_').replace(' ', '_')] = cs2[c]
main = cs2.drop(columns=['Other crops'], errors='ignore')
A['dominant_crop'] = main.idxmax(axis=1); A['dominant_crop_share'] = main.max(axis=1)
sh = main.fillna(0) / 100
A['crop_diversity'] = 1 / (sh ** 2).sum(axis=1).replace(0, np.nan)               # effective number of crops
# groundwater: depth of water table at installation (Table 8.15)
t815 = facts[(facts.tid == '8.15') & (facts.category == 'TOTAL')]
dp = t815.pivot_table(index='admin', columns='measure', values='value', aggfunc='first', observed=True)
deep = [c for c in dp.columns if any(c.endswith(x) for x in ['151-200', '201-250', '251-300', '301-350', '351-400', '401-450', '451 & ABOVE'])]
vdeep = [c for c in dp.columns if any(c.endswith(x) for x in ['301-350', '351-400', '401-450', '451 & ABOVE'])]
A['deep_tw_pct'] = dp[deep].sum(axis=1) / dp['TOTAL TUBEWELLS'] * 100
A['very_deep_tw_pct'] = dp[vdeep].sum(axis=1) / dp['TOTAL TUBEWELLS'] * 100
K = K.drop(columns=[c for c in A.columns if c in K.columns]).merge(A.reset_index().rename(columns={'index': 'admin'}), on='admin', how='left')
# per-unit metrics
K['tractors_per_100_farms'] = K.tractors / K.farms * 100
K['tw_per_1000_acres'] = K.tubewells / K.cultivated_area * 1000
K['large_animals'] = K.cattle + K.buffaloes
K['livestock_per_farm'] = K.livestock_total / K.farms
K['large_animals_per_100ac'] = K.large_animals / K.cultivated_area * 100
K['tenant_pct'] = K.tenant_farms / K.farms * 100
K['owner_pct'] = K.owner_farms / K.farms * 100
K['fragmented_pct'] = K.fragmented_farms / K.farms * 100
K['uncult_pct'] = K.uncultivated_area / K.farm_area * 100
# ---- district typology (rule based, first matching rule wins)
def typ(r):
    if r.level != 'District': return None
    if pd.isna(r.share_wheat): return 'Not classified'
    if r.irrigated_pct < 50: return 'Rainfed (barani) mixed farming'
    if r.share_orchards + r.share_vegetables >= 20: return 'Orchards & vegetables'
    if r.share_rice >= 20: return 'Rice–wheat belt'
    if r.share_cotton >= 10: return 'Cotton–wheat belt'
    if r.share_sugarcane >= 12: return 'Sugarcane belt'
    if r.share_fodder >= 18: return 'Fodder–livestock mixed'
    return 'Irrigated wheat & mixed crops'
K['typology'] = K.apply(typ, axis=1)
K.to_parquet('data/kpi.parquet', index=False)
d = K[K.level == 'District']
print(d.typology.value_counts()); print(d.dominant_crop.value_counts())
print(K[K.level.isin(['Pakistan', 'Province'])][['admin', 'gini', 'small_farm_pct', 'small_farm_area_pct', 'large_farm_area_pct', 'dominant_crop', 'crop_diversity', 'deep_tw_pct']].round(2).to_string())
# data-quality flags: (admin, table) pairs where PBS figures do not reconcile
fl = facts[facts.check.astype(str) != ''][['admin', 'tid']].drop_duplicates().astype(str)
fl.to_parquet('data/flags.parquet', index=False); print('flags', len(fl))
