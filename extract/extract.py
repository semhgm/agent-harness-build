# extract/extract.py
from pathlib import Path
from openai import OpenAI
from schema import PriceList
from clean import clean
from pydantic import ValidationError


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


def extract_with_retry(text: str, max_retries: int = 2) -> tuple[str, int]:
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": text}]
    for attempt in range(1, max_retries + 2):          # 1 ilk deneme + 2 retry
        raw = ask(messages)
        try:
            PriceList.model_validate_json(raw)
            return raw, attempt                         # geçti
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
    text = clean((PAGES / "firma1.html").read_text(encoding="utf-8"))
    raw = extract(text)
    try:
        prices = PriceList.model_validate_json(raw)
        print("✅ GEÇTİ")
        for item in prices.items:
            print("   ", item)
    except ValidationError as e:
        print("❌ REDDEDİLDİ")
        print(e)