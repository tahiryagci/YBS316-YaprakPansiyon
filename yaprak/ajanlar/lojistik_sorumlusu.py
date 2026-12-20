import json

from ..baglam import IsBaglami
from .temel import Ajan


class LojistikSorumlusu(Ajan):
    """Operasyon & lojistik: teslim alma / iade plani."""

    def __init__(self, saglayici):
        super().__init__("Murat", "Lojistik Sorumlusu", "lojistik_sorumlusu.md", saglayici)

    def _gorev_mesaji(self, baglam: IsBaglami) -> str:
        t = baglam.talep
        return (
            f"Ilce: {t['ilce']}\nTeslim alma: {t['baslangic']}  |  Iade: {t['bitis']}\n"
            f"Bitkiler: {json.dumps(t['bitkiler'], ensure_ascii=False)}\n"
            f"Hassas bitkiler: {', '.join(baglam.bakim.get('ozel_bakim', [])) or 'yok'}\n"
            f"Musteri notlari: {t.get('ozel_notlar', '-')}"
        )

    def _baglama_yaz(self, baglam: IsBaglami, sonuc: str) -> None:
        baglam.lojistik = sonuc

    def _cevrimdisi_yanit(self, baglam: IsBaglami) -> str:
        t = baglam.talep
        hassas = ", ".join(baglam.bakim.get("ozel_bakim", [])) or "yok"
        return (
            f"- Teslim alma: {t['baslangic']}, 09:00-11:00, {t['ilce']} adresinden, iklimli kucuk van.\n"
            f"- Hassas bitkiler ({hassas}) ayri, sabitlenmis kasada tasinir.\n"
            f"- Iade: {t['bitis']}, 14:00-16:00, ayni adrese.\n"
            "- Ekip: 2 kisi (asansorsuz bina ihtimaline karsi)."
        )
