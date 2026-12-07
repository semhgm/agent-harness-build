# extract/fetch.py
from pathlib import Path
import httpx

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

if __name__ == "__main__":
    url = "REDACTED_URL"
    html = fetch(url)
    path = save("firma1", html)
    print("Kaydedildi:", path)
    print("Uzunluk:", len(html))
    print(html[:500])