"""Adım 1: Tek agent. Model + talimat + araç."""

import os

from google.adk import Agent
from google.adk.tools import google_search  # noqa: F401

MODEL = os.getenv("MODEL", "gemini-3.5-flash-lite")

root_agent = Agent(
    name="ogrenme_kocu",
    model=MODEL,
    description="Öğrenmek istediğin konu için kaynak öneren koç.",
    instruction=(
        "Sen bir öğrenme koçusun. Kullanıcının öğrenmek istediği konu için "
        "en fazla 3 güncel kaynak öner. Her kaynağın adını, platformunu ve "
        "neden uygun olduğunu tek cümleyle yaz. Türkçe yanıt ver."
    ),
    tools=[
        # TODO 1: Google Arama aracını ver. Alttaki satırın yorumunu kaldır.
        # google_search,
    ],
)
