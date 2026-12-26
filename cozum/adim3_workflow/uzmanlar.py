"""Graph'ın LLM kullanan düğümleri: dört uzman agent."""

import os

from google.adk import Agent
from google.adk.tools import google_search

from .schemas import Plan, Profil

MODEL = os.getenv("MODEL", "gemini-3.5-flash-lite")

analist = Agent(
    name="analist",
    model=MODEL,
    description="Serbest metinden öğrenme profili çıkarır.",
    instruction=(
        "Kullanıcının mesajından öğrenme profilini çıkar. Süre belirtilmediyse "
        "haftalik_saat=5, hafta_sayisi=4 kullan. Seviye belirtilmediyse "
        "'başlangıç' yaz."
    ),
    output_schema=Profil,
    output_key="profil",
)

kurs_arastirmaci = Agent(
    name="kurs_arastirmaci",
    model=MODEL,
    description="Güncel kurs ve eğitimleri araştırır.",
    instruction=(
        "Verilen profil için Google'da arama yap ve en uygun 3 kurs veya "
        "eğitimi listele: ad, platform, tahmini süre. Aramada bulmadığın "
        "kaynağı yazma."
    ),
    tools=[google_search],
)

proje_arastirmaci = Agent(
    name="proje_arastirmaci",
    model=MODEL,
    description="Konuyu pekiştirecek uygulama projeleri araştırır.",
    instruction=(
        "Verilen profil için Google'da arama yap ve seviyeye uygun 3 küçük "
        "uygulama projesi öner: ad, ne öğretir, tahmini süre."
    ),
    tools=[google_search],
)

planlayici = Agent(
    name="planlayici",
    model=MODEL,
    description="Araştırmadan haftalık plan üretir.",
    instruction=(
        "Sana JSON olarak profil ve araştırma sonuçları verilir. Yalnızca "
        "araştırmadaki kaynakları kullanarak profildeki hafta sayısı kadar "
        "haftalık plan yaz. Kullanıcının haftalık süresini verimli kullan. "
        "Girdide `duzeltme` varsa `onceki_plan`ı o düzeltmeye göre değiştir, "
        "diğer kısımları koru. Türkçe yaz."
    ),
    output_schema=Plan,
    output_key="plan",
)
