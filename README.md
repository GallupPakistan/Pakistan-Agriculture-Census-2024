# Pakistan Agricultural Census 2024 Dashboard

*Integrated Digital Count · Farms, Crops, Livestock & Machinery* — developed by Gallup Pakistan Digital Analytics (GPDA).

Interactive Streamlit dashboard of PBS's 7th Agricultural Census 2024 (Integrated Digital Count):
farms & land, irrigation, crops, livestock and machinery, down to 137 districts.

## Run on your computer
```bash
pip install -r requirements.txt
streamlit run app.py
```
Opens at http://localhost:8501

## Deploy on Streamlit Community Cloud (free)
1. Create a new **public** GitHub repository (e.g. `agri-census-dashboard`) and upload everything in this folder
   (GitHub website → *Add file → Upload files*, drag the whole folder content, *Commit*).
2. Go to https://share.streamlit.io → sign in with GitHub → **Create app** → *Deploy a public app from GitHub*.
3. Repository: `<your-user>/agri-census-dashboard`, Branch: `main`, Main file path: `app.py`.
4. *Advanced settings* → Python version 3.12. Choose a custom URL, e.g. `pk-agri-census-2024` → **Deploy**.
5. After 2–3 minutes the app is live at `https://pk-agri-census-2024.streamlit.app`.

Any later change pushed to GitHub redeploys automatically.

## Put it on the WordPress website
Edit the page → add a **Custom HTML** block → paste:
```html
<iframe src="https://pk-agri-census-2024.streamlit.app/?embed=true&embed_options=light_theme"
        style="width:100%;height:1400px;border:0;" loading="lazy"
        title="Pakistan Agricultural Census 2024 Dashboard"></iframe>
```
(replace the URL with your app's URL). `?embed=true` hides Streamlit's own header/footer.
If the site uses a page builder (Elementor etc.) use its *HTML* widget with the same code.

Note: apps on the free tier sleep after a few days without visitors; the first visitor then sees a
"wake up" button for ~30 seconds. Visiting the app once a week (or a paid/own server) avoids this.

## Folder structure
| Path | What |
|---|---|
| `app.py` | Entry point, navigation, sidebar filters |
| `lib.py` | Data loading, formatting, chart and map helpers |
| `views/` | One file per page (Key Findings, Overview, themes, Deep-dive Analysis, Compare, District Profile, Data Explorer, About) |
| `findings.py` | Auto-generated headline findings |
| `data/trends.parquet`, `data/trends_series.parquet` | Census-to-census comparisons (2010/2006/2004 → 2024; tractors & tubewells 1994–2004–2024) taken from the 'At a glance' tables and Tables 15 & 17 of the PBS 2024 national and provincial reports |
| `etl/` | Scripts that extracted the comparison tables from the report PDFs (`pdftotext -layout` output) |
| `report.py` | PDF exports (fonts in `data/fonts`) |
| `data/facts.parquet` | All 72 census tables, long format (one row = one published number) |
| `data/kpi.parquet` | Key indicators per Pakistan / province / division / district, incl. Gini, crop shares, groundwater and farming-system typology |
| `data/flags.parquet` | Area/table pairs where PBS figures do not reconcile (shown as ⚠️) |
| `data/districts_map.geojson` | District boundaries (OCHA/HDX COD-AB, simplified, merged to census districts) |
| `prep_data.py` | Rebuilds `data/` from the cleaned census file: `python prep_data.py path/to/agri_census_2024_clean.parquet` |
| `tests/smoke_test.py` | Opens every page for several areas and reports errors |

## Data
Source: Pakistan Bureau of Statistics, https://www.pbs.gov.pk/content/agriculture-census.
Cleaning, validation and known PBS issues are documented in `Validation_Report.xlsx` (separate folder).

## District trends (earlier censuses)
`data/trends_district.parquet` compares 2024 with the PBS Agricultural Census 2010 (Punjab, Sindh, KP district tables),
Livestock Census 2006 and Agricultural Machinery Census 2004 provincial reports (zip: `Agri_Census_Previous_Years_PBS.zip`).
To rebuild: convert the PDFs to text with `pdftotext -layout`, then
```
python etl/build_old.py "<folder with the 3 census folders>" old_raw.parquet
python etl/build_district_trends.py old_raw.parquet data/kpi.parquet data/trends_district.parquet
```
Districts split after the earlier census are compared on the old boundary; F.R. regions are counted with the district they merged into.
