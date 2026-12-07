# extract/schema.py
from typing import Literal
from pydantic import BaseModel, Field, ValidationError

class PriceItem(BaseModel):
    name: str = Field(min_length=1,
        description="Ürün adı, metinde yazdığı gibi. Kelime ekleme.")
    volume_m3: float | None = Field(gt=0, le=500,
        description="Hacim (m³). Metinde yoksa null.")
    monthly_price: float = Field(ge=100, le=100_000,
        description="Aylık fiyat, TL. '2.500 TL' = 2500.")
    currency: Literal["TRY", "USD", "EUR"] = Field(
        description="Para birimi.")
    vat_included: bool = Field(
        description="Metinde 'KDV hariç' yazıyorsa false, 'KDV dahil' yazıyorsa true.")
    is_promo: bool = Field(
        description="Kampanya ya da aya özel fiyatsa true.")                                     # kampanya fiyatı mı?

class PriceList(BaseModel):
    company: str = Field(min_length=1)
    items: list[PriceItem]

if __name__ == "__main__":
    good = '''{"company":"Firma1","items":[{"name":"Orta Boy Konteyner",
      "volume_m3":3.7,"monthly_price":2500,"currency":"TRY",
      "vat_included":false,"is_promo":true}]}'''
    bad = '''{"company":"Firma1","items":[{"name":"Orta Boy Konteyner",
      "volume_m3":"3,70","monthly_price":2500,"currency":"TL"}]}'''

    print(PriceList.model_validate_json(good))
    try:
        PriceList.model_validate_json(bad)
    except ValidationError as e:
        print(e)