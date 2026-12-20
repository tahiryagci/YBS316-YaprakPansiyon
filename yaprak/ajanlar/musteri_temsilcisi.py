import json
from datetime import date

from ..baglam import IsBaglami
from .temel import JsonAjan


class MusteriTemsilcisi(JsonAjan):
    """Satis & musteri iliskileri: serbest metni yapilandirilmis talebe cevirir."""

    ZORUNLU_ALANLAR = ("musteri_adi", "ilce", "baslangic", "bitis", "bitkiler")

    def __init__(self, saglayici):
        super().__init__("Elif", "Musteri Temsilcisi", "musteri_temsilcisi.md", saglayici)

    def _gorev_mesaji(self, baglam: IsBaglami) -> str:
        return f"Bugunun tarihi: {date.today().isoformat()}\n\nMusteri talebi:\n\"\"\"\n{baglam.ham_talep}\n\"\"\""

    def _sonucu_isle(self, ham: str, baglam: IsBaglami) -> dict:
        talep = super()._sonucu_isle(ham, baglam)
        # Gun sayisini modele birakmiyoruz: Python ile hesapla.
        try:
            gun = (date.fromisoformat(talep["bitis"]) - date.fromisoformat(talep["baslangic"])).days
        except (TypeError, ValueError) as hata:
            raise ValueError(f"Tarih bicimi hatali: {hata}") from hata
        if gun <= 0:
            raise ValueError("Bitis tarihi baslangictan sonra olmali")
        talep["gun_sayisi"] = gun
        for bitki in talep["bitkiler"]:
            bitki["boyut"] = str(bitki.get("boyut", "orta")).lower()
            bitki["adet"] = int(bitki.get("adet", 1))
        return talep

    def _baglama_yaz(self, baglam: IsBaglami, sonuc: dict) -> None:
        baglam.talep = sonuc

    def _cevrimdisi_yanit(self, baglam: IsBaglami) -> str:
        if not baglam.yedek_yapi:
            raise ValueError("Cevrimdisi mod icin senaryoda 'yedek_yapi' gerekli")
        return json.dumps(baglam.yedek_yapi, ensure_ascii=False)
