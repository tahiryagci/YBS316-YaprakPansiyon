import requests

from .temel import LLMSaglayici, SaglayiciHatasi


class GroqSaglayici(LLMSaglayici):
    """Groq (OpenAI uyumlu API, ucretsiz katman, cok hizli Llama modelleri)."""

    _URL = "https://api.groq.com/openai/v1/chat/completions"

    @property
    def ad(self) -> str:
        return "Groq"

    def uret(self, sistem_promptu: str, mesaj: str, json_modu: bool = False) -> str:
        if not self.hazir_mi():
            raise SaglayiciHatasi("GROQ_API_KEY tanimli degil")

        govde = {
            "model": self._model,
            "temperature": 0.4,
            "messages": [
                {"role": "system", "content": sistem_promptu},
                {"role": "user", "content": mesaj},
            ],
        }
        if json_modu:
            govde["response_format"] = {"type": "json_object"}

        try:
            yanit = requests.post(
                self._URL,
                headers={"Authorization": f"Bearer {self._anahtar()}", "Content-Type": "application/json"},
                json=govde,
                timeout=self._zaman_asimi,
            )
            yanit.raise_for_status()
            return yanit.json()["choices"][0]["message"]["content"].strip()
        except requests.RequestException as hata:
            raise SaglayiciHatasi(f"Groq istegi basarisiz: {hata}") from hata
        except (KeyError, IndexError) as hata:
            raise SaglayiciHatasi(f"Groq yaniti beklenmedik bicimde: {hata}") from hata
