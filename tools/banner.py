"""README banner and LinkedIn visual, rendered from HTML with the figures of results/summary.json."""
import base64
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "results" / "summary.json").read_text())
FIG = base64.b64encode((ROOT / "results" / "figures" / "fig1_parity.png").read_bytes()).decode()

p = S["parity"]
STATS = [
    (f"{p['match']} / {p['kpis']}", "KPIs identical to the cent"),
    (f"{p['explained']}", "legacy defects proven"),
    (f"{S['bigquery']['ok']} / {S['bigquery']['models']}", "dbt models BigQuery-ready"),
]

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: %(w)dpx; height: %(h)dpx; font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif; overflow: hidden;
       background: radial-gradient(1200px 700px at 85%% 15%%, #1f4e5f 0%%, transparent 60%%),
                   linear-gradient(120deg, #11151a 0%%, #172630 55%%, #1d3a46 100%%); color: #f3efe6; position: relative; }
.kicker { position: absolute; left: 72px; top: %(kt)dpx; color: #b08a4a; letter-spacing: .28em; font-weight: 700; font-size: 21px; }
h1 { position: absolute; left: 70px; top: %(ht)dpx; font-size: %(hs)dpx; font-weight: 640; letter-spacing: -.01em; line-height: 1.04; color: #f6f1e7; width: %(tw)dpx; }
.sub { position: absolute; left: 72px; top: %(st)dpx; width: %(sw)dpx; font-size: %(ss)dpx; line-height: 1.45; color: #cfcbc1; }
.stats { position: absolute; left: 72px; bottom: 64px; display: flex; gap: 22px; }
.stat { border: 1.5px solid rgba(176,138,74,.55); border-radius: 16px; padding: 20px 28px; background: rgba(17,21,26,.45); }
.stat .v { font-size: 40px; font-weight: 650; color: #f6f1e7; }
.stat .l { font-size: 19px; color: #c9a227; margin-top: 4px; }
.fig { position: absolute; right: 56px; top: %(ft)dpx; width: %(fw)dpx; border-radius: 16px; background: #f6f4ef; padding: 10px;
       box-shadow: 0 30px 70px rgba(0,0,0,.45); }
.fig img { width: 100%%; display: block; border-radius: 10px; }
.stack { position: absolute; right: 60px; bottom: 64px; color: #8d929a; font-size: 18px; letter-spacing: .06em; }
"""


def page(w, h, **k):
    stats = "".join(f'<div class="stat"><div class="v">{v}</div><div class="l">{lbl}</div></div>' for v, lbl in STATS)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS % dict(w=w, h=h, **k)}</style></head><body>
<div class="kicker">DATA ENGINEERING · BI MIGRATION</div>
<h1>BI migration lab</h1>
<div class="sub">A report-based BI on ERP data, migrated to ingestion jobs, dbt and a LookML semantic layer, with a
parity gate that proves every number before cut-over.</div>
<div class="fig"><img src="data:image/png;base64,{FIG}"></div>
<div class="stats">{stats}</div>
<div class="stack">Python · SQL · dbt · BigQuery · LookML</div>
</body></html>"""


def render(html, w, h, out):
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.set_content(html, wait_until="networkidle")
        pg.screenshot(path=str(out))
        b.close()


if __name__ == "__main__":
    render(page(2400, 810, kt=86, ht=126, hs=104, tw=1100, st=262, sw=1000, ss=30, ft=96, fw=1150),
           2400, 810, ROOT / "docs" / "banner.png")
    render(page(2000, 1045, kt=96, ht=140, hs=104, tw=1300, st=300, sw=760, ss=31, ft=330, fw=1060),
           2000, 1045, ROOT / "docs" / "linkedin.png")
    print("ok")
