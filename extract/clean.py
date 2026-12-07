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
    html = (PAGES / "firma1.html").read_text(encoding="utf-8")
    text = clean(html)
    print("HTML:", len(html), "→ temiz:", len(text))
    print(text)