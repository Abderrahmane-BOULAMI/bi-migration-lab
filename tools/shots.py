"""Screenshots of each dashboard tab and the tour GIF (needs a running app: streamlit run app/dashboard.py)."""
import sys
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
TABS = [("Migration cockpit", "cockpit"), ("Sales dashboard", "sales"), ("Production dashboard", "production"),
        ("As-is study", "study")]


def main() -> None:
    SHOTS.mkdir(parents=True, exist_ok=True)
    frames = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page.goto(URL, wait_until="networkidle")
        page.wait_for_selector("text=Parity gate", timeout=120_000)
        time.sleep(4)
        for tab, name in TABS:
            page.get_by_role("tab", name=tab).click()
            time.sleep(5)
            page.screenshot(path=str(SHOTS / f"{name}.png"), full_page=True)
            page.screenshot(path=str(SHOTS / f"_{name}_view.png"))
            for y in (0, 500, 1000):
                page.mouse.wheel(0, y and 500)
                time.sleep(1.2)
                shot = SHOTS / f"_f_{name}_{y}.png"
                page.screenshot(path=str(shot))
                frames.append(Image.open(shot).convert("RGB").resize((1080, 675)))
            page.mouse.wheel(0, -3000)
            time.sleep(0.8)
        b.close()
    pal = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for f in frames]
    pal[0].save(ROOT / "docs" / "tour.gif", save_all=True, append_images=pal[1:], duration=1700, loop=0, optimize=True)
    for f in SHOTS.glob("_*.png"):
        if not f.name.endswith("_view.png"):
            f.unlink()
    print("gif frames:", len(frames))


if __name__ == "__main__":
    main()
