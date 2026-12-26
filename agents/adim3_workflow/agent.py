"""Adım 3: Graph workflow. Sırayı LLM değil, kod belirler.

Şu an düz bir çizgi: START → analist → kurs_arastirmaci → brief_hazirla
→ planlayici → yayinla. Üç TODO bunu gerçek bir graph'a çeviriyor.

TODO'ları sırayla aç. Her blok `edges`'i yeniden tanımlar ve Python son tanımı
kullanır; bu yüzden önceki blokları kapatman gerekmez.
"""

from google.adk import Workflow
from google.adk.workflow import START, JoinNode  # noqa: F401

from .nodes import (  # noqa: F401
    brief_hazirla,
    karar_ver,
    onay_iste,
    plan_kontrol,
    vazgec,
    yayinla,
)
from .uzmanlar import (  # noqa: F401
    analist,
    kurs_arastirmaci,
    planlayici,
    proje_arastirmaci,
)

# Başlangıç: düz çizgi.
edges = [
    (START, analist, kurs_arastirmaci, brief_hazirla, planlayici),
    (planlayici, yayinla),
]

# TODO 3a: İki araştırmacıyı paralel çalıştır. Alttaki bloğun yorumunu kaldır.
# birlestir = JoinNode(name="birlestir")
# edges = [
#     (START, analist, (kurs_arastirmaci, proje_arastirmaci), birlestir),
#     (birlestir, brief_hazirla, planlayici),
#     (planlayici, yayinla),
# ]

# TODO 3b: Planı kodla denetle, sorun varsa planlayıcıya dön. Bloğun yorumunu kaldır.
# edges = [
#     (START, analist, (kurs_arastirmaci, proje_arastirmaci), birlestir),
#     (birlestir, brief_hazirla, planlayici, plan_kontrol),
#     (
#         plan_kontrol,
#         {"uygun": yayinla, "duzelt": planlayici, "vazgec": vazgec},
#     ),
# ]

# TODO 3c: Yayınlamadan önce kullanıcıya sor. Alttaki bloğun yorumunu kaldır.
# edges = [
#     (START, analist, (kurs_arastirmaci, proje_arastirmaci), birlestir),
#     (birlestir, brief_hazirla, planlayici, plan_kontrol),
#     (
#         plan_kontrol,
#         {"uygun": onay_iste, "duzelt": planlayici, "vazgec": vazgec},
#     ),
#     (onay_iste, karar_ver),
#     (karar_ver, {"onaylandi": yayinla, "revize": planlayici}),
# ]

root_agent = Workflow(
    name="ogrenme_plani",
    description="Araştıran, denetleyen ve onay isteyen öğrenme planı takımı.",
    edges=edges,
)
