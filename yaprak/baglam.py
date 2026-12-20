"""Ajanlar arasi iletisim sozlesmesi.

Ajanlar birbirini dogrudan cagirmaz; ortak IsBaglami uzerinden veri
alip verir. Sirket (orkestrator) bu baglami ajandan ajana tasir.
"""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class IsBaglami:
    ham_talep: str                       # musterinin serbest metin talebi
    yedek_yapi: dict | None = None       # cevrimdisi mod icin senaryodaki hazir veri
    talep: dict = field(default_factory=dict)      # MusteriTemsilcisi
    bakim: dict = field(default_factory=dict)      # BotanikUzmani
    lojistik: str = ""                             # LojistikSorumlusu
    fiyat: dict = field(default_factory=dict)      # FinansUzmani
    sozlesme: str = ""                             # HukukDanismani
    teklif: str = ""                               # Ceo
    notlar: list[str] = field(default_factory=list)


@dataclass
class AjanYaniti:
    ajan: str
    rol: str
    kaynak: str          # "Gemini(gemini-3.5-flash)" veya "Cevrimdisi"
    sure_sn: float
    cikti: Any
    uyari: str | None = None
