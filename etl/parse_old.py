import re, sys, pandas as pd
ADM = re.compile(r"^\s*([A-Z][A-Z0-9 .,'&()/\-]*?\b(DISTRICT|PROVINCE|DIVISION|AGENCY|AGENCIES|PAKISTAN|F\.?\s?R\.?[A-Z .]*|AREAS?|TRIBAL AREA[A-Z ]*))\s*$")
NUM = re.compile(r"(?<![\w.])(-|\*|[Xxv]|\d+(?:\.\d+)?)(?![\w.])")

def tokens(s):
    return [0.0 if t == "-" else (float("nan") if t in ("*", "X", "x", "v") else float(t)) for t in NUM.findall(s)]

def sections(lines, tno, start_pat):
    """yield lines of table tno (all pages)"""
    cur = None
    for ln in lines:
        m = re.match(start_pat, ln)
        if m: cur = m.group(1)
        if cur == tno: yield ln

def parse_rowtable(path, tno, start_pat=r"^\s*TABLE(?: NO)?\s+([0-9.]+?)\.?\s{2,}", name_cols=None):
    """Machinery/livestock style: one row per admin unit: NAME ... numbers"""
    lines = open(path, encoding="utf-8", errors="ignore").read().split("\n")
    out = []
    for ln in sections(lines, tno, start_pat):
        m = re.match(r"^\s{0,3}([A-Z][A-Z0-9 .,'&()/\-]*?[A-Z)])\s{2,}([-\d][-\d\s.*]*)$", ln.rstrip())
        if m:
            vals = tokens(m.group(2))
            if vals: out.append((re.sub(r"\s+", " ", m.group(1)).strip(), vals))
    return out

def parse_blocktable(path, tno):
    """2010 agri style: admin header line then 'PRIVATE FARMS - TOTAL ... numbers'"""
    lines = open(path, encoding="utf-8", errors="ignore").read().split("\n")
    out, adm, taken = [], None, set()
    for ln in sections(lines, tno, r"^TABLE\s+([0-9.]+)\s"):
        s = re.sub(r"D\s+ISTRICT", "DISTRICT", ln.rstrip())
        if s and not s[0].isspace() and "TOTAL" not in s and re.fullmatch(r"[A-Z][A-Z .\-()]*?(DISTRICT(\s*\(UN-SETTLED\))?|PROVINCE|AGENCY|DIVISION)|F\.R\.\s?[A-Z .\-]+", s.strip()):
            adm = re.sub(r"\s+", " ", s).strip(); continue
        if adm and "TOTAL" in ln and "FARMS" in ln and adm not in taken:
            rest = ln.split("TOTAL", 1)[1]
            rest = re.sub(r"\.{2,}", " ", rest)
            vals = tokens(rest)
            if vals: out.append((adm, vals)); taken.add(adm)
    return out
