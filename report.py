"""PDF exports (Key Findings, District Profile) with fpdf2."""
import os, re, datetime
import pandas as pd
from fpdf import FPDF
from lib import DATA, short, scope_label

FONT = os.path.join(DATA, "fonts")
GREEN = (11, 59, 44); GOLD = (246, 196, 69); GREY = (91, 107, 99)

class PDF(FPDF):
    def __init__(self, title, subtitle):
        super().__init__(format="A4"); self.t, self.s = title, subtitle
        self.add_font("dv", "", os.path.join(FONT, "DejaVuSans.ttf")); self.add_font("dv", "B", os.path.join(FONT, "DejaVuSans-Bold.ttf"))
        self.set_auto_page_break(True, 16); self.add_page()
    def header(self):
        self.set_fill_color(*GREEN); self.rect(0, 0, 210, 30, "F")
        self.set_fill_color(*GOLD); self.rect(0, 30, 210, 1.4, "F")
        self.image(os.path.join(DATA, "gpda_logo.png"), x=150, y=7, w=50)
        self.set_xy(12, 8); self.set_text_color(255, 255, 255); self.set_font("dv", "B", 16); self.cell(135, 8, self.t)
        self.set_xy(12, 17); self.set_font("dv", "", 9.5); self.cell(135, 6, self.s); self.set_y(38); self.set_text_color(20, 36, 28)
    def footer(self):
        self.set_y(-12); self.set_font("dv", "", 7.5); self.set_text_color(*GREY)
        self.cell(0, 5, f"Source: Pakistan Bureau of Statistics, 7th Agricultural Census 2024. Prepared by Gallup Pakistan Digital Analytics. Generated {datetime.date.today():%d %b %Y}.   Page {self.page_no()}", align="C")

def clean(t): return re.sub(r"<[^>]+>", "", t)

def rich(pdf, html, size=10):
    """write text with <b> segments"""
    pdf.set_font("dv", "", size)
    for part in re.split(r"(<b>.*?</b>)", html):
        if not part: continue
        if part.startswith("<b>"): pdf.set_font("dv", "B", size); pdf.write(5.4, clean(part)); pdf.set_font("dv", "", size)
        else: pdf.write(5.4, clean(part))
    pdf.ln(7.5)

def table(pdf, df, widths=None):
    widths = widths or [190 / len(df.columns)] * len(df.columns)
    pdf.set_font("dv", "B", 8.5); pdf.set_fill_color(234, 246, 240)
    for c, w in zip(df.columns, widths): pdf.cell(w, 7, str(c), border=0, fill=True)
    pdf.ln(); pdf.set_font("dv", "", 8.5)
    for i, (_, r) in enumerate(df.iterrows()):
        if i % 2: pdf.set_fill_color(247, 249, 248)
        else: pdf.set_fill_color(255, 255, 255)
        for v, w in zip(r.values, widths): pdf.cell(w, 6.2, "" if v is None or (isinstance(v, float) and pd.isna(v)) else str(v), fill=True)
        pdf.ln()

def findings_pdf(sel):
    from findings import build, leaders
    pdf = PDF(f"Key Findings — {scope_label(sel)}", "Pakistan Agricultural Census 2024 Dashboard · auto-generated summary")
    for ic, t, txt in build(sel):
        pdf.set_font("dv", "B", 11.5); pdf.set_text_color(*GREEN); pdf.cell(0, 7, t, new_x="LMARGIN", new_y="NEXT"); pdf.set_text_color(30, 40, 35)
        rich(pdf, txt)
    L = leaders(sel)
    if L:
        pdf.set_font("dv", "B", 11.5); pdf.set_text_color(*GREEN); pdf.cell(0, 8, "District standouts", new_x="LMARGIN", new_y="NEXT"); pdf.set_text_color(30, 40, 35)
        table(pdf, pd.DataFrame([(t, w, v) for ic, t, w, v in L], columns=["Indicator", "District", "Value"]), [70, 60, 60])
    return bytes(pdf.output())

def profile_pdf(district, division, province, rows):
    pdf = PDF(f"District Profile — {short(district)}", f"{short(division)} Division, {province} · Pakistan Agricultural Census 2024 Dashboard")
    df = pd.DataFrame(rows)
    df["Indicator"] = df["Indicator"].str.replace("⚠️ ", "(!) ", regex=False)
    whole = [c for c in df.columns if c.startswith("Change vs earlier census (")]
    df = df.rename(columns=lambda c: "Rank" + c[c.index(" (of"):] if c.startswith("Rank in") else {"District share of province": "Share of prov."}.get(c, c) if not c.startswith("Change vs earlier") else "Change vs earlier")
    if "Change vs earlier" in df: df["Change vs earlier"] = df["Change vs earlier"].str.replace("⚠", "(!)", regex=False)
    table(pdf, df, [50, 24, 26, 28, 28, 34] if df.shape[1] == 6 else [64, 28, 30, 34, 34])
    if df["Indicator"].str.startswith("(!)").any():
        pdf.ln(3); pdf.set_font("dv", "", 8); pdf.multi_cell(0, 4.5, "(!) PBS's own tables do not add up for this figure, or the figure looks implausible; shown as published.")
    if "Change vs earlier" in df:
        pdf.ln(2); pdf.set_font("dv", "", 8); pdf.multi_cell(0, 4.5, "Change vs earlier: 2024 compared with the Agricultural Census 2010 (land & crops), Livestock Census 2006 and Agricultural Machinery Census 2004. (!) = change above +300% or below -75%; earlier censuses were sample-based, so check before quoting.")
    if whole:
        pdf.ln(2); pdf.set_font("dv", "", 8); pdf.multi_cell(0, 4.5, "The change column compares the " + whole[0].split("(", 1)[1].rstrip(")") + ", because the district was split after the earlier census.")
    return bytes(pdf.output())
