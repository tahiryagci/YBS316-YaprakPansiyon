import json
import re
import time
from abc import ABC, abstractmethod
from pathlib import Path

from ..baglam import AjanYaniti, IsBaglami
from ..saglayicilar import LLMSaglayici, SaglayiciHatasi

PROMPT_KLASORU = Path(__file__).resolve().parents[2] / "prompts"


class Ajan(ABC):
    """Tum kurumsal rollerin soyut temel sinifi.

    - Kapsulleme : sistem promptu __sistem_promptu alaninda, salt okunur.
    - Kalitim    : her rol bu siniftan turer.
    - Cok bicimlilik: calis() herkes icin ayni; adimlari (_gorev_mesaji,
      _sonucu_isle, _baglama_yaz, _cevrimdisi_yanit) her rol kendine gore ezer.
      (Template Method kalibi)
    """

    JSON_MODU = False

    def __init__(self, ad: str, rol: str, prompt_dosyasi: str, saglayici: LLMSaglayici | None):
        self._ad = ad
        self._rol = rol
        self._saglayici = saglayici
        self.__sistem_promptu = (PROMPT_KLASORU / prompt_dosyasi).read_text(encoding="utf-8")

    # --- Salt okunur ozellikler (kapsulleme) ------------------------
    @property
    def ad(self) -> str:
        return self._ad

    @property
    def rol(self) -> str:
        return self._rol

    @property
    def sistem_promptu(self) -> str:
        return self.__sistem_promptu

    @property
    def model_bilgisi(self) -> str:
        return repr(self._saglayici) if self._saglayici else "Cevrimdisi"

    # --- Template Method --------------------------------------------
    def calis(self, baglam: IsBaglami) -> AjanYaniti:
        baslangic = time.perf_counter()
        uyari = None
        self._hazirlik(baglam)
        try:
            if self._saglayici is None:
                raise SaglayiciHatasi("cevrimdisi mod secildi")
            ham = self._saglayici.uret(self.__sistem_promptu, self._gorev_mesaji(baglam), self.JSON_MODU)
            sonuc = self._sonucu_isle(ham, baglam)
            kaynak = self.model_bilgisi
        except (SaglayiciHatasi, ValueError) as hata:
            uyari = str(hata)
            sonuc = self._sonucu_isle(self._cevrimdisi_yanit(baglam), baglam)
            kaynak = "Cevrimdisi (yedek yanit)"
        self._baglama_yaz(baglam, sonuc)
        return AjanYaniti(self._ad, self._rol, kaynak, round(time.perf_counter() - baslangic, 2), sonuc, uyari)

    # --- Alt siniflarin ezdigi adimlar ------------------------------
    def _hazirlik(self, baglam: IsBaglami) -> None:
        """Model cagrisindan once yapilacak is (varsayilan: yok)."""

    @abstractmethod
    def _gorev_mesaji(self, baglam: IsBaglami) -> str:
        """Bu rol modele ne soyleyecek?"""

    def _sonucu_isle(self, ham: str, baglam: IsBaglami):
        return ham.strip()

    @abstractmethod
    def _baglama_yaz(self, baglam: IsBaglami, sonuc) -> None:
        """Sonucu ortak baglamdaki kendi alanina yazar."""

    @abstractmethod
    def _cevrimdisi_yanit(self, baglam: IsBaglami) -> str:
        """API yoksa veya hata olursa kullanilan yedek yanit."""

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self._ad} | {self.model_bilgisi}>"


class JsonAjan(Ajan):
    """Ciktisi yapilandirilmis JSON olmasi gereken ajanlar icin ara sinif
    (cok seviyeli kalitim ornegi)."""

    JSON_MODU = True
    ZORUNLU_ALANLAR: tuple[str, ...] = ()

    def _sonucu_isle(self, ham: str, baglam: IsBaglami) -> dict:
        eslesme = re.search(r"\{.*\}", ham, re.DOTALL)
        if not eslesme:
            raise ValueError(f"{self._ad}: JSON bulunamadi")
        try:
            veri = json.loads(eslesme.group(0))
        except json.JSONDecodeError as hata:
            raise ValueError(f"{self._ad}: JSON cozulemedi ({hata})") from hata
        eksik = [a for a in self.ZORUNLU_ALANLAR if a not in veri]
        if eksik:
            raise ValueError(f"{self._ad}: eksik alanlar {eksik}")
        return veri
