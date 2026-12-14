import streamlit as st
from lib import page_header, section
page_header("About the Data", st.session_state["sel"], "Sources, preparation and definitions")
with st.container(border=True):
  st.markdown('<div class="about-body"></div>', unsafe_allow_html=True)
  st.markdown("""
**Source.** Pakistan Bureau of Statistics (PBS), *7th Agricultural Census 2024 — Integrated Digital Count* (agriculture, livestock and machinery censuses combined).
National and provincial statistical tables (Tables 1.1–8.16), downloaded from [pbs.gov.pk](https://www.pbs.gov.pk/content/agriculture-census) in December 2026.

**Earlier censuses (for trends).** Pakistan and province comparisons use the "at a glance" tables in PBS's 2024 national and provincial reports.
District and division comparisons use the earlier PBS reports: *Agricultural Census 2010* (Punjab, Sindh and Khyber Pakhtunkhwa district tables — the Balochistan
tables are not on the PBS website), *Livestock Census 2006* and *Agricultural Machinery Census 2004* (all four provinces). Every earlier district table was checked:
its districts add up exactly to the province total in the same report, and the province totals equal PBS's 2024 summary tables.
Districts created after the earlier census are compared on the old boundary (for example Sujawal + Thatta against old Thatta, the seven Karachi districts against old Karachi);
the former tribal areas (F.R. regions) are counted with the districts they merged into. Earlier censuses were sample-based and 2024 is a complete count, so very large
district changes (above +300% or below −75%) are marked ⚠.

**Coverage.** Punjab, Sindh, Khyber Pakhtunkhwa, Balochistan and Islamabad, down to 137 districts (incl. Cholistan Area and Malakand Protected Area).
Gilgit-Baltistan and AJK are not in the published district tables.

**How the data was prepared.** All ~1.08 million numbers in PBS's Excel tables were read and accounted for; none were dropped.
Corrections made to PBS layout problems (all logged):
- a missing district label in Balochistan Table 7.5 (Musakhel) was restored using the division total;
- district blocks printed twice with different figures — the copy matching the division total was kept;
- misaligned cells in Table 8.11 were moved to the right district; "Owned/Rented" rows in Table 8.16 were labelled;
- name spellings standardised (Keamari, Surab).

Where PBS's own figures do not add up (about 0.3% of checks, e.g. a division value ≠ sum of its districts), the published figure is shown unchanged.

**Caution.** Khyber District (KP) shows about 756,000 farms on 332,000 acres (0.4 acre per farm), far out of line with other districts. PBS had earlier reported a typing error for Khyber; the figure is shown as published.

**Definitions.** Areas are in acres. *Cropped area* counts land once per crop season, so it can exceed cultivated area; *cropping intensity* = cropped ÷ cultivated × 100.
Crop-mix acres for minor crops are derived from PBS's percentage shares (Table 6.5).

**Map.** District boundaries: OCHA / HDX Common Operational Dataset (Pakistan, 2026 release). Keamari is drawn with Karachi West; Hub, Usta Mohammad and Murree polygons are merged into their parent districts as used in the census.
""")

section("Glossary")
with st.container(border=True):
    st.markdown('<div class="about-body"></div>', unsafe_allow_html=True)
    st.markdown("""
| Term | Meaning |
|---|---|
| **Farm** | All land operated as one unit by one person or household (owned, rented or both). |
| **Farm area** | Total land of the farm: cultivated + uncultivated (culturable waste, forest, un-cultivable). |
| **Cultivated area** | Net area sown during the year plus current fallow. |
| **Cropped area** | Area under crops counted once for every season it is cropped (Kharif, Rabi) plus orchards — can exceed cultivated area. |
| **Cropping intensity** | Cropped area ÷ cultivated area × 100. 157% means land carries 1.57 crops a year on average. |
| **Actually irrigated** | Cultivated area that received irrigation during the census year. |
| **Owner / Owner-cum-tenant / Tenant** | Farm operated on own land / own plus rented land / rented land only. |
| **Fragmented farm** | Farm made up of two or more separate pieces of land. |
| **Kharif / Rabi** | Summer (sown Apr–Jun) / winter (sown Oct–Dec) crop seasons. |
| **Barani** | Rain-fed cultivation without irrigation. |
| **Land inequality (Gini)** | 0 = every farm has the same land, 1 = one farm has all land. Approximated from the nine farm-size classes. |
| **Crop diversity** | Effective number of crops = 1 ÷ Σ(share²). 1 = a single crop. |
| **Deep tubewells** | Share of tubewells installed where the water table was deeper than 150 feet. |
| **Farming system** | Rule-based district classification on the Deep-dive Analysis page (not an official PBS typology). |
""")
