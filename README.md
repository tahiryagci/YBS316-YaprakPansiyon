# 🌿 Yaprak Pansiyon — Ajanik Bitki Oteli

> GitHub: https://github.com/tahiryagci/YBS316-YaprakPansiyon
> Tanıtım videosu: https://youtu.be/2XU6ZgVAz2Q
> YBS316 Nesne Yönelimli Programlama · Ajanik Şirket Ödevi
> Ad Soyad: Tahir YAĞCI · Öğrenci No: 20230305019 · Şube: `<...>`

**"Bitkileriniz bizde, aklınız tatilde kalsın."**

Yaprak Pansiyon, sahipleri tatildeyken veya iş seyahatindeyken saksı bitkilerini evden teslim alan,
sera koşullarında bakan ve geri getiren hayali bir "bitki oteli"dir. Müşterinin serbest metinle
yazdığı talep, 6 yapay zekâ ajanından oluşan şirket tarafından uçtan uca işlenir ve sonunda
müşteriye fiyatlı, sözleşmeli bir teklif mektubu çıkar.

## Ajan kadrosu

| Sıra | Ajan | Rol (alan) | Model | Görev |
|---|---|---|---|---|
| 1 | Elif | Müşteri Temsilcisi (satış & müşteri ilişkileri) | Groq · GPT-OSS 120B | Serbest metni yapılandırılmış JSON talebe çevirir |
| 2 | Dr. Defne | Botanik Uzmanı (operasyon / sektörel) | Gemini | Bitki başına bakım planı ve risk seviyesi |
| 3 | Murat | Lojistik Sorumlusu (operasyon & lojistik) | Groq · GPT-OSS 120B | Teslim alma / iade planı |
| 4 | Kerem | Finans Uzmanı (finans) | Groq · GPT-OSS 120B | Fiyatı Python'la kesin hesaplar, model yalnızca açıklar |
| 5 | Av. Zeynep | Hukuk Danışmanı (hukuk) | Gemini | Sorumluluk sınırlarıyla sözleşme maddeleri |
| 6 | Tahir Bey | CEO (üst yönetim) | Gemini | Tüm çıktıları birleştirir, teklifi onaylar |

`Sirket` sınıfı orkestratördür (Facade + Mediator): ajanlar birbirini tanımaz, verileri ortak
`IsBaglami` nesnesi üzerinden alıp verir.

## Kurulum

```bash
python -m venv venv
# Windows: venv\Scripts\activate   |   macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
```

`.env` dosyasına anahtarlarınızı yazın (ikisi de ücretsiz):
- Gemini: https://aistudio.google.com/apikey → `GEMINI_API_KEY`
- Groq: https://console.groq.com/keys → `GROQ_API_KEY`

İsteğe bağlı: Groq yerine yerel model için `HIZLI_SAGLAYICI=ollama` yazın ve `ollama pull llama3.2` çalıştırın.

## Çalıştırma

```bash
python main.py                                         # varsayılan senaryo (yılbaşı tatili)
python main.py --senaryo senaryolar/is_seyahati.json   # ikinci senaryo
python main.py --talep "Ben Ali, 3 gün yokum, Üsküdar, 2 kaktüs"   # kendi talebiniz
python main.py --cevrimdisi                            # anahtarsız demo (yedek yanıtlar)
```

Her çalıştırma:
- konsola adım adım çıktı yazar (hangi ajan, hangi model, kaç saniye),
- `logs/calisma_<tarih>.log` dosyasına günlük kaydeder,
- nihai teklifi `ciktilar/teklif_<tarih>.md` olarak kaydeder.

Bir model hata verirse veya anahtar yoksa, ilgili ajan **yedek yanıta** düşer ve log'a uyarı yazar;
sistem durmaz.

## Klasör yapısı

```
main.py                     giriş noktası, şirketin kurulumu (hangi ajan hangi model)
yaprak/
  sirket.py                 Sirket: orkestratör (Facade + Mediator)
  baglam.py                 IsBaglami, AjanYaniti: ajanlar arası veri sözleşmesi
  ajanlar/
    temel.py                Ajan (soyut) ve JsonAjan (ara sınıf)
    musteri_temsilcisi.py   botanik_uzmani.py   lojistik_sorumlusu.py
    finans_uzmani.py        hukuk_danismani.py  ceo.py
  saglayicilar/
    temel.py                LLMSaglayici (soyut), SaglayiciHatasi
    gemini.py  groq.py  ollama.py
prompts/                    her ajanın sistem promptu (.md)
senaryolar/                 örnek iş senaryoları (.json)
logs/                       çalıştırma günlükleri
```

## OOP tasarımı (özet)

- **Sınıf ve nesne:** Her rol bir sınıf; `main.py` içinde nesneleri oluşturulup `Sirket`e `ise_al()` ile eklenir.
- **Kapsülleme:** `Ajan.__sistem_promptu` (salt okunur property), `LLMSaglayici.__anahtar`
  (API anahtarı dışarıdan okunamaz), `FinansUzmani.__tarife` ve `__hesapla()`, `Sirket.__akis`.
- **Kalıtım:** `Ajan` → `JsonAjan` → `MusteriTemsilcisi`, `BotanikUzmani` (çok seviyeli);
  `Ajan` → `LojistikSorumlusu`, `FinansUzmani`, `HukukDanismani`, `Ceo`;
  `LLMSaglayici` → `GeminiSaglayici`, `GroqSaglayici`, `OllamaSaglayici`.
- **Çok biçimlilik:** `Sirket` her ajana aynı `calis(baglam)` komutunu verir; her rol
  `_gorev_mesaji`, `_sonucu_isle`, `_baglama_yaz`, `_cevrimdisi_yanit` metotlarını kendine göre ezer.
  `FinansUzmani` ayrıca `_hazirlik` kancasını ezerek modeli çağırmadan önce fiyatı hesaplar.
  Ajanlar hangi sağlayıcıyı kullandığını bilmez: hepsi `uret()` arayüzünü çağırır.
- **Kalıplar:** Template Method (`Ajan.calis`), Strategy (değiştirilebilir sağlayıcılar),
  Facade + Mediator (`Sirket.talebi_isle`).

## Güvenlik

API anahtarları yalnızca `.env` dosyasından okunur. `.env` dosyası `.gitignore` içindedir ve teslim edilmez;
anahtarsız şablon `.env.example` olarak verilmiştir.