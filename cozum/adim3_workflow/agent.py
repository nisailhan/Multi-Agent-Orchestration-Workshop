"""Adım 3: Graph workflow. Sırayı LLM değil, kod belirler.

START → analist → (kurs_arastirmaci ‖ proje_arastirmaci) → birlestir
      → brief_hazirla → planlayici → plan_kontrol
           ├─ duzelt → planlayici
           ├─ vazgec → vazgec
           └─ uygun  → onay_iste → karar_ver
                                     ├─ revize    → planlayici
                                     └─ onaylandi → yayinla
"""

from google.adk import Workflow
from google.adk.workflow import START, JoinNode

from .nodes import (
    brief_hazirla,
    karar_ver,
    onay_iste,
    plan_kontrol,
    vazgec,
    yayinla,
)
from .uzmanlar import analist, kurs_arastirmaci, planlayici, proje_arastirmaci

birlestir = JoinNode(name="birlestir")

root_agent = Workflow(
    name="ogrenme_plani",
    description="Araştıran, denetleyen ve onay isteyen öğrenme planı takımı.",
    edges=[
        (START, analist, (kurs_arastirmaci, proje_arastirmaci), birlestir),
        (birlestir, brief_hazirla, planlayici, plan_kontrol),
        (
            plan_kontrol,
            {"uygun": onay_iste, "duzelt": planlayici, "vazgec": vazgec},
        ),
        (onay_iste, karar_ver),
        (karar_ver, {"onaylandi": yayinla, "revize": planlayici}),
    ],
)
