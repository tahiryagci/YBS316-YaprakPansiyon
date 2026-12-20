import json

from ..baglam import IsBaglami
from .temel import Ajan


class HukukDanismani(Ajan):
    """Hukuk: teklife eklenecek hizmet sozlesmesi maddeleri."""

    def __init__(self, saglayici):
        super().__init__("Av. Zeynep", "Hukuk Danismani", "hukuk_danismani.md", saglayici)

    def _gorev_mesaji(self, baglam: IsBaglami) -> str:
        t = baglam.talep
        riskler = [b for b in baglam.bakim.get("bitkiler", []) if b.get("risk") == "yuksek"]
        return (
            f"Musteri: {t['musteri_adi']}\nSure: {t['baslangic']} - {t['bitis']} ({t['gun_sayisi']} gun)\n"
            f"Yuksek riskli bitkiler: {json.dumps(riskler, ensure_ascii=False)}\n"
            f"Toplam ucret: {baglam.fiyat['genel_toplam']} TL\n"
            f"Musteri notlari: {t.get('ozel_notlar', '-')}"
        )

    def _baglama_yaz(self, baglam: IsBaglami, sonuc: str) -> None:
        baglam.sozlesme = sonuc

    def _cevrimdisi_yanit(self, baglam: IsBaglami) -> str:
        return (
            "1. Hizmet, belirtilen tarihler arasinda bitki bakimi ve tasimayi kapsar.\n"
            "2. Dogal yaslanma veya teslimden once var olan hastaliklardan dogan kayiplardan sirket sorumlu degildir.\n"
            "3. Sirket ihmalinden dogan kayiplarda tazminat, ilgili bitkinin bakim ucretinin 3 katiyla sinirlidir.\n"
            "4. Iade tarihinden 3 gun once yapilan iptallerde ucretin %50'si iade edilir.\n"
            "5. Musteri, teslim aninda bitkilerin fotografli durum tutanagini onaylar."
        )
