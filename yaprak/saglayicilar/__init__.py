"""Dil modeli saglayicilari (Strategy kalibi).

Her saglayici ayni arayuzu (LLMSaglayici.uret) uygular; ajan hangi
saglayiciyi kullandigini bilmek zorunda degildir.
"""
from .temel import LLMSaglayici, SaglayiciHatasi
from .gemini import GeminiSaglayici
from .groq import GroqSaglayici
from .ollama import OllamaSaglayici

__all__ = [
    "LLMSaglayici",
    "SaglayiciHatasi",
    "GeminiSaglayici",
    "GroqSaglayici",
    "OllamaSaglayici",
]
