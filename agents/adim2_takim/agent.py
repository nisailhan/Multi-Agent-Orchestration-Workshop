"""Adım 2: Agent takımı. Kimin ne zaman çalışacağına koordinatör LLM karar verir."""

import os

from google.adk import Agent
from google.adk.tools import AgentTool, google_search

MODEL = os.getenv("MODEL", "gemini-3.5-flash-lite")

arastirmaci = Agent(
    name="arastirmaci",
    model=MODEL,
    description="Bir konu için güncel kurs ve kaynakları internette araştırır.",
    instruction=(
        "Verilen konu ve seviye için Google'da arama yap. En fazla 4 kaynak "
        "listele: ad, platform, tahmini süre. Aramada bulmadığın kaynağı yazma."
    ),
    tools=[google_search],
)

# TODO 2a: İkinci uzmanı ekle. Alttaki bloğun yorumunu kaldır.
# planlayici = Agent(
#     name="planlayici",
#     model=MODEL,
#     description="Kaynak listesinden haftalık çalışma planı çıkarır.",
#     instruction=(
#         "Sana verilen kaynakları ve haftalık süreyi kullanarak hafta hafta "
#         "çalışma planı yaz. Her haftaya bir odak, kaynak, süre ve somut çıktı koy."
#     ),
# )

root_agent = Agent(
    name="koordinator",
    model=MODEL,
    description="Öğrenme planı takımını yöneten koordinatör.",
    instruction=(
        "Sen bir öğrenme planı takımının koordinatörüsün. İşi kendin yapma:\n"
        "1. Kaynak bulmak için `arastirmaci` aracını çağır.\n"
        "2. Bulunan kaynakları, kullanıcının seviyesini ve süresini "
        "`planlayici` aracına ver.\n"
        "3. Planı kullanıcıya Türkçe sun."
    ),
    tools=[
        AgentTool(agent=arastirmaci),
        # TODO 2b: İkinci uzmanı araç olarak ver. Alttaki satırın yorumunu kaldır.
        # AgentTool(agent=planlayici),
    ],
)
