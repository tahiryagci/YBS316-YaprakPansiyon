from ..baglam import IsBaglami
from .temel import Ajan


class Ceo(Ajan):
    """Ust yonetim: tum birimlerin ciktisini birlestirip musteriye nihai teklifi onaylar."""

    def __init__(self, saglayici):
        super().__init__("Tahir Bey", "CEO", "ceo.md", saglayici)

    def _gorev_mesaji(self, baglam: IsBaglami) -> str:
        t, f = baglam.talep, baglam.fiyat
        return (
            f"MUSTERI: {t['musteri_adi']} ({t['ilce']}), {t['baslangic']} - {t['bitis']}\n\n"
            f"BOTANIK RAPORU:\n{baglam.bakim}\n\n"
            f"LOJISTIK PLANI:\n{baglam.lojistik}\n\n"
            f"FIYAT (kesin, degistirme): genel toplam {f['genel_toplam']} TL\n{f.get('aciklama', '')}\n\n"
            f"SOZLESME MADDELERI:\n{baglam.sozlesme}"
        )

    def _baglama_yaz(self, baglam: IsBaglami, sonuc: str) -> None:
        baglam.teklif = sonuc

    def _cevrimdisi_yanit(self, baglam: IsBaglami) -> str:
        t, f = baglam.talep, baglam.fiyat
        bitkiler = ", ".join(f"{b['adet']} {b['ad']}" for b in t["bitkiler"])
        return (
            f"Sayin {t['musteri_adi']},\n\n"
            f"{bitkiler} icin {t['baslangic']} - {t['bitis']} tarihleri arasindaki konaklama teklifimiz hazir.\n"
            f"Toplam ucret: {f['genel_toplam']} TL (KDV dahil).\n\n"
            f"Lojistik:\n{baglam.lojistik}\n\nSozlesme ozeti:\n{baglam.sozlesme}\n\n"
            "Bitkileriniz bizde, aklınız tatilde kalsın.\nYaprak Pansiyon - Tahir Bey, CEO\n\n"
            "[IC NOT] KARAR: ONAYLANDI"
        )
