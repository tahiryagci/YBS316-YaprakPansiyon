import json
import logging
from datetime import datetime
from pathlib import Path

from .ajanlar import Ajan
from .baglam import AjanYaniti, IsBaglami

KOK = Path(__file__).resolve().parents[1]


class Sirket:
    """Orkestrator (Facade + Mediator).

    Disaridan tek bir metot gorunur: talebi_isle(). Ajanlar birbirini
    tanimaz; is akisini ve baglam aktarimini Sirket yonetir.
    """

    def __init__(self, ad: str, slogan: str):
        self._ad = ad
        self._slogan = slogan
        self.__akis: list[Ajan] = []          # kapsulleme: disaridan erisilemez
        self.__log = self.__logger_kur()

    # --- Kadro yonetimi ---------------------------------------------
    def ise_al(self, ajan: Ajan) -> "Sirket":
        if any(type(a) is type(ajan) for a in self.__akis):
            raise ValueError(f"{ajan.rol} zaten kadroda: roller tekrar etmemeli")
        self.__akis.append(ajan)
        return self

    @property
    def kadro(self) -> tuple[Ajan, ...]:
        return tuple(self.__akis)

    # --- Facade -----------------------------------------------------
    def talebi_isle(self, ham_talep: str, yedek_yapi: dict | None = None) -> IsBaglami:
        baglam = IsBaglami(ham_talep=ham_talep, yedek_yapi=yedek_yapi)
        self.__log.info("=" * 70)
        self.__log.info(f"{self._ad.upper()}  -  {self._slogan}")
        self.__log.info("=" * 70)
        self.__log.info("Kadro:")
        for ajan in self.__akis:
            self.__log.info(f"  - {ajan.ad:<11} {ajan.rol:<20} -> {ajan.model_bilgisi}")
        self.__log.info("-" * 70)
        self.__log.info(f"GELEN TALEP:\n{ham_talep.strip()}")

        for sira, ajan in enumerate(self.__akis, 1):
            # Cok bicimlilik: ayni cagri, her rolde farkli davranis
            yanit = ajan.calis(baglam)
            self.__adim_yaz(sira, yanit)

        self.__kaydet(baglam)
        return baglam

    # --- Yardimcilar ------------------------------------------------
    def __adim_yaz(self, sira: int, y: AjanYaniti) -> None:
        self.__log.info("-" * 70)
        self.__log.info(f"[ADIM {sira}] {y.ajan} ({y.rol})  |  model: {y.kaynak}  |  {y.sure_sn} sn")
        if y.uyari:
            self.__log.warning(f"  ! Uyari: {y.uyari}")
        cikti = json.dumps(y.cikti, ensure_ascii=False, indent=2) if isinstance(y.cikti, dict) else y.cikti
        self.__log.info(cikti)

    def __kaydet(self, baglam: IsBaglami) -> None:
        damga = datetime.now().strftime("%Y%m%d_%H%M%S")
        dosya = KOK / "ciktilar" / f"teklif_{damga}.md"
        dosya.parent.mkdir(exist_ok=True)
        dosya.write_text(f"# {self._ad} - Musteri Teklifi\n\n{baglam.teklif}\n", encoding="utf-8")
        self.__log.info("=" * 70)
        self.__log.info(f"Nihai teklif kaydedildi: {dosya.relative_to(KOK)}")

    def __logger_kur(self) -> logging.Logger:
        log = logging.getLogger("yaprak")
        log.setLevel(logging.INFO)
        log.handlers.clear()
        bicim = logging.Formatter("%(message)s")
        konsol = logging.StreamHandler()
        konsol.setFormatter(bicim)
        log.addHandler(konsol)
        klasor = KOK / "logs"
        klasor.mkdir(exist_ok=True)
        dosya = logging.FileHandler(klasor / f"calisma_{datetime.now():%Y%m%d_%H%M%S}.log", encoding="utf-8")
        dosya.setFormatter(logging.Formatter("%(asctime)s | %(message)s", "%H:%M:%S"))
        log.addHandler(dosya)
        return log
