# extract/clean.py
from pathlib import Path
from bs4 import BeautifulSoup

PAGES = Path(__file__).parent / "pages"

def clean(html: str, limit: int = 6000) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()                       # bu etiketleri sil
    text = soup.get_text(separator="\n", strip=True)
    return text[:limit]                       # modele gidecek metni sınırla

if __name__ == "__main__":
    out = []
    for path in sorted(PAGES.glob("*.html")):           # pages/ içindeki tüm sayfalar
        html = path.read_text(encoding="utf-8")
        text = clean(html)
        out.append(f"===== {path.stem} =====")
        out.append(f"HTML: {len(html)} -> temiz: {len(text)}")
        out.append(text + "\n")
    Path("temiz.txt").write_text("\n".join(out), encoding="utf-8")   # UTF-8 ile kendimiz yazıyoruz
    print("Yazıldı: temiz.txt")