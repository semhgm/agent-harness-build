# extract/eval_extract.py
import json
from datetime import datetime
from pathlib import Path
from pydantic import ValidationError
from schema import PriceList
from clean import clean
from extract import extract_with_retry

HERE = Path(__file__).parent
PAGES = HERE / "pages"
RESULTS = HERE / "results"
EXPECTED = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))

def key(item):
    # İsimle değil sayılarla karşılaştır (model ismi biraz farklı yazabilir)
    return (item["volume_m3"], item["monthly_price"], item["vat_included"], item["is_promo"])

def score(raw: str, expected: dict) -> dict:
    r = {"valid": False, "count_ok": False, "all_ok": False, "raw": raw}
    try:
        got = PriceList.model_validate_json(raw).model_dump()
    except ValidationError as e:
        r["error"] = str(e)
        return r
    r["valid"] = True
    got_keys = sorted(key(i) for i in got["items"])
    exp_keys = sorted(key(i) for i in expected["items"])
    r["count_ok"] = len(got_keys) == len(exp_keys)
    r["all_ok"] = got_keys == exp_keys
    return r

def run(page: str = "firma1", n: int = 10, max_retries: int = 2):
    text = clean((PAGES / f"{page}.html").read_text(encoding="utf-8"))
    runs = []
    for i in range(n):
        raw, attempts = extract_with_retry(text, max_retries)
        s = score(raw, EXPECTED[page])
        s["run"] = i + 1
        s["attempts"] = attempts
        runs.append(s)
        print(f"{i + 1}/{n}", "✅" if s["all_ok"] else "❌", f"(deneme: {attempts})")

    # Önce kaydet, sonra özetle
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"{page}_{datetime.now():%Y%m%d_%H%M%S}.json"
    out.write_text(json.dumps(runs, ensure_ascii=False, indent=2), encoding="utf-8")

    for k in ["valid", "count_ok", "all_ok"]:
        print(f"{k}: {sum(r[k] for r in runs)}/{n}")
    print(f"ilk denemede geçen: {sum(r['attempts'] == 1 and r['valid'] for r in runs)}/{n}")
    print("Kaydedildi:", out)

if __name__ == "__main__":
    for page in EXPECTED:                     # expected.json'daki her firma: firma1, firma2, firma3
        print(f"\n===== {page} =====")
        run(page, n=10, max_retries=2)