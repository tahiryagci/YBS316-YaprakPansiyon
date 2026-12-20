import requests

from .temel import LLMSaglayici, SaglayiciHatasi


class OllamaSaglayici(LLMSaglayici):
    """Yerel Ollama modeli (anahtar gerekmez, istege bagli)."""

    def __init__(self, model: str, url: str = "http://localhost:11434", zaman_asimi: int = 120):
        super().__init__(model=model, anahtar=None, zaman_asimi=zaman_asimi)
        self._url = url.rstrip("/")

    @property
    def ad(self) -> str:
        return "Ollama"

    def hazir_mi(self) -> bool:  # anahtar gerekmez: ust sinifi ezer
        return bool(self._model)

    def uret(self, sistem_promptu: str, mesaj: str, json_modu: bool = False) -> str:
        govde = {
            "model": self._model,
            "stream": False,
            "messages": [
                {"role": "system", "content": sistem_promptu},
                {"role": "user", "content": mesaj},
            ],
        }
        if json_modu:
            govde["format"] = "json"
        try:
            yanit = requests.post(f"{self._url}/api/chat", json=govde, timeout=self._zaman_asimi)
            yanit.raise_for_status()
            return yanit.json()["message"]["content"].strip()
        except requests.RequestException as hata:
            raise SaglayiciHatasi(f"Ollama istegi basarisiz: {hata}") from hata
        except KeyError as hata:
            raise SaglayiciHatasi(f"Ollama yaniti beklenmedik bicimde: {hata}") from hata
