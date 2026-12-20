from ..baglam import IsBaglami
from .temel import Ajan


class FinansUzmani(Ajan):
    """Finans: fiyati Python ile KESIN hesaplar, model yalnizca aciklama yazar.

    Rakamlarin dil modeline birakilmamasi bilincli bir tasarim kararidir.
    Tarife ozel (__tarife) tutulur: disaridan degistirilemez.
    """

    def __init__(self, saglayici):
        super().__init__("Kerem", "Finans Uzmani", "finans_uzmani.md", saglayici)
        self.__tarife = {
            "gunluk": {"kucuk": 20, "orta": 35, "buyuk": 60},   # TL / bitki / gun
            "ozel_bakim_gunluk": 15,                              # TL / bitki / gun
            "tasima": {"yakin": 300, "uzak": 450},               # TL (gidis + donus)
            "uzun_konaklama_gun": 14,
            "uzun_konaklama_indirim": 0.10,
            "kdv": 0.20,
        }
        self.__yakin_ilceler = {"kadikoy", "uskudar", "atasehir", "maltepe", "besiktas", "sisli", "kartal", "pendik"}

    def _hazirlik(self, baglam: IsBaglami) -> None:
        baglam.fiyat = self.__hesapla(baglam)

    def __hesapla(self, baglam: IsBaglami) -> dict:
        t, tr = baglam.talep, self.__tarife
        gun = t["gun_sayisi"]
        ozel = set(baglam.bakim.get("ozel_bakim", []))
        kalemler = []
        for b in t["bitkiler"]:
            birim = tr["gunluk"].get(b["boyut"], tr["gunluk"]["orta"])
            if b["ad"] in ozel:
                birim += tr["ozel_bakim_gunluk"]
            kalemler.append({"bitki": b["ad"], "adet": b["adet"], "gunluk_birim": birim,
                             "tutar": birim * b["adet"] * gun})
        bakim_toplam = sum(k["tutar"] for k in kalemler)
        indirim = round(bakim_toplam * tr["uzun_konaklama_indirim"], 2) if gun >= tr["uzun_konaklama_gun"] else 0
        ilce = self.__ascii(t["ilce"])
        tasima = tr["tasima"]["yakin" if ilce in self.__yakin_ilceler else "uzak"]
        ara = bakim_toplam - indirim + tasima
        kdv = round(ara * tr["kdv"], 2)
        return {"gun": gun, "kalemler": kalemler, "bakim_toplam": bakim_toplam, "indirim": indirim,
                "tasima": tasima, "ara_toplam": ara, "kdv": kdv, "genel_toplam": round(ara + kdv, 2)}

    @staticmethod
    def __ascii(metin: str) -> str:
        return metin.translate(str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")).lower().strip()

    def _gorev_mesaji(self, baglam: IsBaglami) -> str:
        return f"Hesaplanan fiyat dokumu (degistirme, sadece acikla):\n{baglam.fiyat}"

    def _sonucu_isle(self, ham: str, baglam: IsBaglami) -> dict:
        return {**baglam.fiyat, "aciklama": ham.strip()}

    def _baglama_yaz(self, baglam: IsBaglami, sonuc: dict) -> None:
        baglam.fiyat = sonuc

    def _cevrimdisi_yanit(self, baglam: IsBaglami) -> str:
        f = baglam.fiyat
        return (f"{f['gun']} gunluk bakim {f['bakim_toplam']} TL, uzun konaklama indirimi {f['indirim']} TL, "
                f"tasima {f['tasima']} TL, KDV {f['kdv']} TL. Toplam: {f['genel_toplam']} TL.")
