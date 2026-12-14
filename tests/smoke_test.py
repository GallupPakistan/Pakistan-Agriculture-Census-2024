from streamlit.testing.v1 import AppTest
import sys
pages=["views/provinces.py", "views/trends.py","views/fruits.py","views/findings.py","views/analysis.py","views/compare.py","views/overview.py","views/farms.py","views/irrigation.py","views/crops.py","views/livestock.py","views/machinery.py","views/district.py","views/explorer.py","views/about.py"]
scen=[("All Pakistan",None,None),("Khyber Pakhtunkhwa","Peshawar Division","Khyber District"),("Punjab",None,None),("Sindh","Hyderabad Division","Badin District"),("Islamabad",None,None),("Balochistan","Loralai Division",None)]
for p,dv,d in scen:
    for pg in pages:
        at=AppTest.from_file("../app.py",default_timeout=60)
        at.session_state["f_prov"]=p
        if dv: at.session_state["f_div"]=dv
        if d: at.session_state["f_dist"]=d
        at.switch_page(pg); at.run()
        errs=[e.value for e in at.exception]
        print(p,dv,d,pg,'ERR' if errs else 'ok', (errs[0][:300] if errs else ''))
