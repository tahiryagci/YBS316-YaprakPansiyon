import json

from ..baglam import IsBaglami
from .temel import JsonAjan

# Cevrimdisi mod icin kucuk bir bilgi tabani
_BILINEN = {
    "orkide": ("7 gunde bir daldirma", "parlak, dolayli isik", "yuksek", True),
    "monstera": ("toprak ustu 3 cm kuruyunca", "yari golge", "orta", False),
    "kaktus": ("kisin ayda bir", "dogrudan gunes", "dusuk", False),
    "sukulent": ("kisin ayda bir", "dogrudan gunes", "dusuk", False),
    "pothos": ("haftada bir", "golge-yari golge", "dusuk", False),
    "feslegen": ("2 gunde bir", "gunde 6 saat gunes", "yuksek", True),
}


class BotanikUzmani(JsonAjan):
    """Operasyon / sektorel uzman: her bitki icin bakim plani ve risk."""

    ZORUNLU_ALANLAR = ("bitkiler", "ozel_bakim")

    def __init__(self, saglayici):
        super().__init__("Dr. Defne", "Botanik Uzmani", "botanik_uzmani.md", saglayici)

    def _gorev_mesaji(self, baglam: IsBaglami) -> str:
        t = baglam.talep
        return (
            f"Konaklama suresi: {t['gun_sayisi']} gun ({t['baslangic']} - {t['bitis']})\n"
            f"Bitkiler: {json.dumps(t['bitkiler'], ensure_ascii=False)}\n"
            f"Musteri notlari: {t.get('ozel_notlar', '-')}"
        )

    def _baglama_yaz(self, baglam: IsBaglami, sonuc: dict) -> None:
        baglam.bakim = sonuc

    def _cevrimdisi_yanit(self, baglam: IsBaglami) -> str:
        bitkiler, ozel = [], []
        for b in baglam.talep["bitkiler"]:
            anahtar = next((k for k in _BILINEN if k in b["tur"].lower()), None)
            sulama, isik, risk, ozel_mi = _BILINEN.get(anahtar, ("haftada bir", "dolayli isik", "orta", False))
            bitkiler.append({"ad": b["ad"], "sulama": sulama, "isik": isik, "risk": risk})
            if ozel_mi:
                ozel.append(b["ad"])
        return json.dumps({"bitkiler": bitkiler, "ozel_bakim": ozel,
                           "genel_not": "Bitkiler sera bolumunde 20-22 C'de tutulacak."}, ensure_ascii=False)
