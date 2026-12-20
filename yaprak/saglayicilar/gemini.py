import requests

from .temel import LLMSaglayici, SaglayiciHatasi


class GeminiSaglayici(LLMSaglayici):
    """Google Gemini API (REST, ucretsiz kota ile kullanilabilir)."""

    _URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    @property
    def ad(self) -> str:
        return "Gemini"

    def uret(self, sistem_promptu: str, mesaj: str, json_modu: bool = False) -> str:
        if not self.hazir_mi():
            raise SaglayiciHatasi("GEMINI_API_KEY tanimli degil")

        govde = {
            "system_instruction": {"parts": [{"text": sistem_promptu}]},
            "contents": [{"role": "user", "parts": [{"text": mesaj}]}],
            "generationConfig": {"temperature": 0.4},
        }
        if json_modu:
            govde["generationConfig"]["responseMimeType"] = "application/json"

        try:
            yanit = requests.post(
                self._URL.format(model=self._model),
                headers={"x-goog-api-key": self._anahtar(), "Content-Type": "application/json"},
                json=govde,
                timeout=self._zaman_asimi,
            )
            yanit.raise_for_status()
            veri = yanit.json()
            return veri["candidates"][0]["content"]["parts"][0]["text"].strip()
        except requests.RequestException as hata:
            raise SaglayiciHatasi(f"Gemini istegi basarisiz: {hata}") from hata
        except (KeyError, IndexError) as hata:
            raise SaglayiciHatasi(f"Gemini yaniti beklenmedik bicimde: {hata}") from hata
