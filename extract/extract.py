# extract/extract.py
from pathlib import Path
from openai import OpenAI
from schema import PriceList
from clean import clean
from pydantic import ValidationError
import re



PAGES = Path(__file__).parent / "pages"
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

SYSTEM = ("Metinden depo fiyatlarını çıkar. Sadece metinde yazanı kullan, "
          "fiyatı yazmayan ürünleri ekleme, hiçbir şey uydurma. "
          " /no_think")

def ask(messages: list) -> str:
    resp = client.chat.completions.create(
        model="qwen3:8b",
        messages=messages,
        response_format={"type": "json_schema",
                         "json_schema": {"name": "price_list",
                                         "schema": PriceList.model_json_schema()}},
    )
    return resp.choices[0].message.content


def extract(text: str) -> str:
    # Tek deneme (eski davranış, baseline için duruyor)
    return ask([{"role": "system", "content": SYSTEM},
                {"role": "user", "content": text}])


def short_errors(e: ValidationError) -> str:
    # Pydantic'in uzun hatasını kısa satırlara çevir: "items.2.monthly_price: ..."
    return "\n".join(f"{'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors())

def detect_vat(text: str) -> bool | None:
    t = text.lower()
    # Önce "hariç" anlamına gelen ifadeler
    if re.search(r"\+\s*kdv|kdv\s*hari[çc]|kdv\s*dahil\s*de[ğg]il|kdv\S*\s*(bedeli\s*)?(ilave|eklen)", t):
        return False
    # Sonra "dahil" (ama "dahil mi?" sorusu değil)
    if re.search(r"kdv\s*dahil(?!\s*mi)", t):
        return True
    return None 

def extract_with_retry(text: str, max_retries: int = 2) -> tuple[str, int]:
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": text}]
    for attempt in range(1, max_retries + 2):          # 1 ilk deneme + 2 retry
        raw = ask(messages)
        try:
            prices = PriceList.model_validate_json(raw)     # cevabı Python nesnesine çevir
            vat = detect_vat(text)                          # kod sayfaya bakıp karar veriyor
            if vat is not None:                             # emin olduysa
                for item in prices.items:
                    item.vat_included = vat                 # modelin yazdığının üzerine yaz
                raw = prices.model_dump_json()              # tekrar JSON'a çevir
            return raw, attempt                             # geçti                     # geçti
        except ValidationError as e:
            if attempt == max_retries + 1:
                return raw, attempt                     # hak bitti, hatalı haliyle dön
            messages += [
                {"role": "assistant", "content": raw},
                {"role": "user", "content":
                    "Çıktın doğrulamadan geçmedi:\n" + short_errors(e) +
                    "\nFiyatı metinde yazmayan ürünü listeden ÇIKAR, fiyat uydurma. "
                    "Düzeltilmiş JSON'u ver."},
            ]


if __name__ == "__main__":
    for path in sorted(PAGES.glob("*.html")):            # pages/ içindeki tüm .html dosyaları
        html = path.read_text(encoding="utf-8")
        text = clean(html)
        print(f"\n===== {path.stem} =====")              # path.stem: "firma2.html" → "firma2"
        print("HTML:", len(html), "→ temiz:", len(text))
        print(text)