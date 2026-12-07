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

def extract(text: str) -> str:
    resp = client.chat.completions.create(
        model="qwen3:8b",
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": text}],
        response_format={"type": "json_schema",
                         "json_schema": {"name": "price_list",
                                         "schema": PriceList.model_json_schema()}},
    )
    return resp.choices[0].message.content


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