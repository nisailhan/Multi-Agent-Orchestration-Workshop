"""Graph'ın LLM kullanmayan düğümleri. Hepsi sıradan Python, token harcamaz."""

from __future__ import annotations

import json
from typing import Any

from google.adk import Context, Event
from google.adk.events import RequestInput

# Takımın kuralı: haftalık sürenin en fazla %80'i planlanır, kalanı tampondur.
# Planlayıcıya bu kuralı bilerek söylemiyoruz; kontrol düğümü yakalıyor.
TAMPON_ORANI = 0.8
MAX_DUZELTME = 3


def brief_hazirla(ctx: Context, node_input: Any) -> str:
    """Profil ile araştırma sonuçlarını planlayıcı için birleştirir."""
    ctx.state["arastirma"] = node_input
    ctx.state["duzeltme_sayisi"] = 0
    return _planlayici_girdisi(ctx)


def plan_kontrol(ctx: Context, node_input: Any) -> Any:
    """Planı kurallara göre denetler ve sonraki düğümü seçer."""
    profil, plan = ctx.state["profil"], ctx.state["plan"]
    sinir = profil["haftalik_saat"] * TAMPON_ORANI
    sorunlar = []

    if len(plan["haftalar"]) != profil["hafta_sayisi"]:
        sorunlar.append(
            f"Plan {profil['hafta_sayisi']} hafta olmalı, "
            f"{len(plan['haftalar'])} hafta yazılmış."
        )
    for h in plan["haftalar"]:
        if h["saat"] > sinir:
            sorunlar.append(
                f"{h['hafta']}. hafta {h['saat']:g} saat; tampon kuralına göre "
                f"en fazla {sinir:g} saat olabilir."
            )

    ctx.state["sorunlar"] = sorunlar
    if not sorunlar:
        ctx.route = "uygun"
        return plan

    ctx.state["duzeltme_sayisi"] = ctx.state.get("duzeltme_sayisi", 0) + 1
    if ctx.state["duzeltme_sayisi"] > MAX_DUZELTME:
        ctx.route = "vazgec"
        return sorunlar

    ctx.route = "duzelt"
    return _planlayici_girdisi(ctx, " ".join(sorunlar))


def onay_iste(ctx: Context):
    """Workflow'u durdurur ve kullanıcının yanıtını bekler."""
    yield RequestInput(
        message=(
            f"{plan_metni(ctx.state['plan'])}\n\n"
            "Onaylıyorsan **onay** yaz. Değişiklik istiyorsan ne istediğini yaz."
        )
    )


def karar_ver(ctx: Context, node_input: Any) -> Any:
    """Kullanıcının yanıtına göre yayınlar veya planlayıcıya geri döner."""
    yanit = _yanit_metni(node_input)
    if yanit.strip(" .!").lower() in {"onay", "onaylıyorum", "evet", "ok"}:
        ctx.route = "onaylandi"
        return ctx.state["plan"]

    ctx.state["duzeltme_sayisi"] = 0
    ctx.route = "revize"
    return _planlayici_girdisi(ctx, f"Kullanıcının isteği: {yanit}")


def yayinla(ctx: Context) -> Event:
    """Son planı kullanıcıya gösterir."""
    return Event(message=f"✅ Planın hazır!\n\n{plan_metni(ctx.state['plan'])}")


def vazgec(ctx: Context) -> Event:
    """Sonsuz döngü yerine dürüst bir hata mesajı."""
    return Event(
        message=(
            f"{MAX_DUZELTME} düzeltmeye rağmen kurallara uyan bir plan çıkmadı: "
            + " ".join(ctx.state["sorunlar"])
        )
    )


def plan_metni(plan: dict[str, Any]) -> str:
    satirlar = [
        f"### {plan['baslik']}",
        "",
        "| Hafta | Odak | Kaynak | Çıktı | Saat |",
        "|---|---|---|---|---|",
    ]
    for h in plan["haftalar"]:
        satirlar.append(
            f"| {h['hafta']} | {h['odak']} | {h['kaynak']} | {h['cikti']} "
            f"| {h['saat']:g} |"
        )
    return "\n".join(satirlar)


def _planlayici_girdisi(ctx: Context, duzeltme: str | None = None) -> str:
    girdi = {"profil": ctx.state["profil"], "arastirma": ctx.state["arastirma"]}
    if duzeltme:
        girdi["onceki_plan"] = ctx.state["plan"]
        girdi["duzeltme"] = duzeltme
    return json.dumps(girdi, ensure_ascii=False)


def _yanit_metni(yanit: Any) -> str:
    if isinstance(yanit, dict):
        yanit = next(iter(yanit.values()), "")
    return str(yanit)
