from abc import ABC, abstractmethod


class SaglayiciHatasi(Exception):
    """Model cagrisi basarisiz oldugunda firlatilir."""


class LLMSaglayici(ABC):
    """Tum dil modeli saglayicilarinin soyut temel sinifi.

    Kapsulleme: API anahtari __anahtar alaninda saklanir, disaridan
    okunamaz; yalnizca alt siniflar _anahtar() ile erisir.
    """

    def __init__(self, model: str, anahtar: str | None = None, zaman_asimi: int = 60):
        self._model = model
        self.__anahtar = anahtar
        self._zaman_asimi = zaman_asimi

    # --- Kapsulleme -------------------------------------------------
    def _anahtar(self) -> str | None:
        return self.__anahtar

    @property
    def model(self) -> str:
        return self._model

    @property
    @abstractmethod
    def ad(self) -> str:
        """Saglayicinin gorunen adi (or. 'Gemini')."""

    def hazir_mi(self) -> bool:
        """Anahtar gerekiyorsa tanimli mi? (Ollama bunu ezer.)"""
        return bool(self.__anahtar)

    # --- Cok bicimlilik ---------------------------------------------
    @abstractmethod
    def uret(self, sistem_promptu: str, mesaj: str, json_modu: bool = False) -> str:
        """Sistem promptu + kullanici mesajindan metin uretir."""

    def __repr__(self) -> str:
        return f"{self.ad}({self._model})"
