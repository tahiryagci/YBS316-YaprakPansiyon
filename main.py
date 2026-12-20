"""Yaprak Pansiyon - giris noktasi.

Kullanim:
    python main.py                              # varsayilan senaryo
    python main.py --senaryo senaryolar/acil_talep.json
    python main.py --talep "Yarin 5 gunlugune..."  # serbest metin
    python main.py --cevrimdisi                 # API anahtari olmadan demo
"""
import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv

from yaprak.ajanlar import BotanikUzmani, Ceo, FinansUzmani, HukukDanismani, LojistikSorumlusu, MusteriTemsilcisi
from yaprak.saglayicilar import GeminiSaglayici, GroqSaglayici, OllamaSaglayici
from yaprak.sirket import Sirket


def saglayicilari_kur(cevrimdisi: bool) -> dict:
    """Anahtarlar yalnizca .env'den okunur; koda yazilmaz."""
    if cevrimdisi:
        return {"guclu": None, "hizli": None}

    gemini = GeminiSaglayici(os.getenv("GEMINI_MODEL", "gemini-3.5-flash"), os.getenv("GEMINI_API_KEY"), zaman_asimi=180)
    if os.getenv("HIZLI_SAGLAYICI", "groq").lower() == "ollama":
        hizli = OllamaSaglayici(os.getenv("OLLAMA_MODEL", "llama3.2"), os.getenv("OLLAMA_URL", "http://localhost:11434"))
    else:
        hizli = GroqSaglayici(os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), os.getenv("GROQ_API_KEY"))
    return {"guclu": gemini, "hizli": hizli}


def sirketi_kur(cevrimdisi: bool = False) -> Sirket:
    s = saglayicilari_kur(cevrimdisi)
    return (
        Sirket("Yaprak Pansiyon", "Bitkileriniz bizde, aklınız tatilde kalsın.")
        .ise_al(MusteriTemsilcisi(s["hizli"]))   # hizli + JSON cikarimi
        .ise_al(BotanikUzmani(s["guclu"]))       # alan bilgisi + akil yurutme
        .ise_al(LojistikSorumlusu(s["hizli"]))   # kisa, kurala dayali plan
        .ise_al(FinansUzmani(s["hizli"]))        # rakam Python'da, model sadece aciklar
        .ise_al(HukukDanismani(s["guclu"]))      # dikkatli, nuansli metin
        .ise_al(Ceo(s["guclu"]))                 # tum ciktilari birlestirme
    )


def main() -> None:
    load_dotenv()
    p = argparse.ArgumentParser(description="Yaprak Pansiyon ajanik sirket simulasyonu")
    p.add_argument("--senaryo", default="senaryolar/tatil_talebi.json")
    p.add_argument("--talep", help="Senaryo yerine serbest metin talep")
    p.add_argument("--cevrimdisi", action="store_true", help="Model cagirmadan yedek yanitlarla calis")
    a = p.parse_args()

    if a.talep:
        ham, yedek = a.talep, None
    else:
        senaryo = json.loads(Path(a.senaryo).read_text(encoding="utf-8"))
        ham, yedek = senaryo["ham_talep"], senaryo.get("yedek_yapi")

    sirketi_kur(a.cevrimdisi).talebi_isle(ham, yedek)


if __name__ == "__main__":
    main()