# extract/fetch.py
from pathlib import Path
import httpx
import json

PAGES = Path(__file__).parent / "pages"   # extract/pages klasörü

def fetch(url: str) -> str:
    r = httpx.get(url, timeout=20, follow_redirects=True,
                  headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()          # 404/500 gelirse hata ver, devam etme
    return r.text                 # sayfanın HTML'i

def save(name: str, html: str) -> Path:
    PAGES.mkdir(exist_ok=True)    # klasör yoksa oluştur
    path = PAGES / f"{name}.html"
    path.write_text(html, encoding="utf-8")
    return path

FIRMS = json.loads((Path(__file__).parent / "firms.json").read_text(encoding="utf-8"))

if __name__ == "__main__":
        for name, url in FIRMS.items():
            if (PAGES / f"{name}.html").exists():
                print(name, "→ zaten var, atlandı")
                continue
            html = fetch(url)                  # ❌ if'in içinde kalmış
            path = save(name, html)
            print(name, "→", len(html), "karakter")
