"""API anahtarı ve internet gerektirmeyen testler: LLM yerine senaryo oynatılır.

Çalıştır: python -m unittest discover -s tests -v
"""

import asyncio
import filecmp
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import ModuleType as types_modulu

from google.adk import Runner
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.sessions import InMemorySessionService
from google.genai import types

KOK = Path(__file__).resolve().parent.parent
ADIMLAR = ["adim1_tek_agent", "adim2_takim", "adim3_workflow"]


class SahteLlm(BaseLlm):
    """Sıradaki hazır yanıtı döndürür ve gelen istekleri kaydeder."""

    model: str = "sahte"
    yanitlar: list = []
    istekler: list = []

    async def generate_content_async(self, llm_request, stream=False):
        self.istekler.append(str(llm_request.contents))
        yanit = self.yanitlar.pop(0) if len(self.yanitlar) > 1 else self.yanitlar[0]
        yield LlmResponse(
            content=types.Content(role="model", parts=[types.Part(text=yanit)])
        )


def plan(saat, hafta=2):
    return json.dumps(
        {
            "baslik": "Plan",
            "haftalar": [
                {"hafta": i + 1, "odak": "o", "kaynak": "k", "cikti": "c", "saat": saat}
                for i in range(hafta)
            ],
        }
    )


def yukle(klasor, adim, hazirla=None):
    """`agents/` ve `cozum/` aynı modül adlarını kullandığı için temiz yükler.

    Workflow agent'ları kurulurken kopyaladığı için sahte modeller, `hazirla`
    ile agent.py yüklenmeden önce takılır.
    """
    for ad in [m for m in sys.modules if m.split(".")[0] in ADIMLAR]:
        del sys.modules[ad]
    sys.path.insert(0, str(KOK / klasor))
    try:
        if hazirla:
            # Paketi `__init__` (dolayısıyla agent.py) çalışmadan tanıt.
            paket = types_modulu(adim)
            paket.__path__ = [str(KOK / klasor / adim)]
            sys.modules[adim] = paket
            hazirla(importlib.import_module(f"{adim}.uzmanlar"))
        return importlib.import_module(f"{adim}.agent")
    finally:
        sys.path.pop(0)


def todo_ac(kaynak, *todolar):
    """Katılımcı gibi, verilen TODO'ların altındaki bloğun yorumunu kaldırır."""
    acik, sonuc = False, []
    for satir in kaynak.splitlines():
        baslik = re.match(r"\s*# TODO (\w+):", satir)
        if baslik:
            acik = baslik[1] in todolar
        elif acik and re.match(r"\s*#", satir):
            satir = re.sub(r"# ?", "", satir, count=1)
        else:
            acik = False
        sonuc.append(satir)
    return "\n".join(sonuc) + "\n"


class Akis:
    """Adım 3'ü sahte modellerle uçtan uca çalıştırır."""

    def __init__(self, planlar, klasor="cozum"):
        profil = json.dumps(
            {
                "konu": "ADK",
                "seviye": "orta",
                "hedef": "agent yazmak",
                "haftalik_saat": 5,
                "hafta_sayisi": 2,
            }
        )
        yanitlar = {
            "analist": [profil],
            "kurs_arastirmaci": ["KURS-SONUCU"],
            "proje_arastirmaci": ["PROJE-SONUCU"],
            "planlayici": planlar,
        }
        self.llm = {
            ad: SahteLlm(yanitlar=list(y), istekler=[]) for ad, y in yanitlar.items()
        }

        def sahte_modelleri_tak(uzmanlar):
            for ad, llm in self.llm.items():
                getattr(uzmanlar, ad).model = llm
                getattr(uzmanlar, ad).tools = []

        m = yukle(klasor, "adim3_workflow", sahte_modelleri_tak)
        self.servis = InMemorySessionService()
        self.runner = Runner(
            app_name="t",
            node=m.root_agent,
            session_service=self.servis,
            auto_create_session=True,
        )

    async def gonder(self, parca):
        metin, soru = "", None
        async for e in self.runner.run_async(
            user_id="u",
            session_id="s",
            new_message=types.Content(role="user", parts=[parca]),
        ):
            for fc in e.get_function_calls():
                soru = fc
            for p in (e.content.parts if e.content else None) or []:
                metin += p.text or ""
        return metin, soru

    async def basla(self):
        return await self.gonder(types.Part(text="ADK öğrenmek istiyorum"))

    async def yanitla(self, soru, metin):
        return await self.gonder(
            types.Part(
                function_response=types.FunctionResponse(
                    id=soru.id, name=soru.name, response={"result": metin}
                )
            )
        )

    async def state(self):
        s = await self.servis.get_session(app_name="t", user_id="u", session_id="s")
        return s.state

    def cagri(self, ad):
        return len(self.llm[ad].istekler)


class WorkshopTest(unittest.TestCase):
    def test_tum_adimlar_yuklenir(self):
        for klasor in ("agents", "cozum"):
            for adim in ADIMLAR:
                with self.subTest(f"{klasor}/{adim}"):
                    self.assertTrue(yukle(klasor, adim).root_agent.name)

    def test_kontrol_istegi_gonderir(self):
        """İstemci erken kapanırsa istek sunucuya hiç ulaşmaz."""
        gelen = []

        class Sunucu(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                gelen.append(self.path)
                govde = json.dumps(
                    {"candidates": [{"content": {"parts": [{"text": "merhaba"}]}}]}
                ).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(govde)))
                self.end_headers()
                self.wfile.write(govde)

            def log_message(self, *_):
                pass

        with HTTPServer(("127.0.0.1", 0), Sunucu) as sunucu:
            threading.Thread(target=sunucu.serve_forever, daemon=True).start()
            sonuc = subprocess.run(
                [sys.executable, str(KOK / "kontrol.py")],
                capture_output=True,
                text=True,
                timeout=60,
                env={
                    **os.environ,
                    "MODEL": "sahte",
                    "GOOGLE_API_KEY": "sahte",
                    "GOOGLE_GENAI_USE_ENTERPRISE": "0",
                    "GOOGLE_GEMINI_BASE_URL": f"http://127.0.0.1:{sunucu.server_port}",
                },
            )
            sunucu.shutdown()
        self.assertEqual(sonuc.returncode, 0, sonuc.stdout + sonuc.stderr)
        self.assertIn("merhaba", sonuc.stdout)
        self.assertEqual(len(gelen), 1)

    def test_ortak_dosyalar_ayni(self):
        for ad in ("nodes.py", "schemas.py", "uzmanlar.py"):
            self.assertTrue(
                filecmp.cmp(
                    KOK / "agents/adim3_workflow" / ad,
                    KOK / "cozum/adim3_workflow" / ad,
                    shallow=False,
                ),
                ad,
            )

    def test_baslangic_kodu_calisir(self):
        async def f():
            a = Akis([plan(5)], klasor="agents")
            metin, soru = await a.basla()
            self.assertIn("Planın hazır", metin)
            self.assertIsNone(soru)
            self.assertEqual(a.cagri("proje_arastirmaci"), 0)

        asyncio.run(f())

    def test_todolar_yalniz_yorum_kaldirarak_tamamlanir(self):
        with tempfile.TemporaryDirectory() as gecici:
            shutil.copytree(KOK / "agents", gecici, dirs_exist_ok=True)

            def ac(adim, *todolar):
                kaynak = (KOK / "agents" / adim / "agent.py").read_text("utf-8")
                yeni = todo_ac(kaynak, *todolar)
                self.assertNotEqual(kaynak, yeni)
                (Path(gecici) / adim / "agent.py").write_text(yeni, "utf-8")
                importlib.invalidate_caches()
                shutil.rmtree(Path(gecici) / adim / "__pycache__", ignore_errors=True)

            ac("adim1_tek_agent", "1")
            self.assertEqual(len(yukle(gecici, "adim1_tek_agent").root_agent.tools), 1)

            ac("adim2_takim", "2a", "2b")
            araclar = yukle(gecici, "adim2_takim").root_agent.tools
            self.assertEqual([a.name for a in araclar], ["arastirmaci", "planlayici"])

            async def f():
                ac("adim3_workflow", "3a")
                a = Akis([plan(5)], klasor=gecici)
                metin, soru = await a.basla()
                self.assertIn("Planın hazır", metin)
                self.assertIsNone(soru)
                self.assertEqual(a.cagri("proje_arastirmaci"), 1)
                self.assertEqual(a.cagri("planlayici"), 1)

                ac("adim3_workflow", "3a", "3b")
                a = Akis([plan(5), plan(4)], klasor=gecici)
                metin, soru = await a.basla()
                self.assertIn("Planın hazır", metin)
                self.assertIsNone(soru)
                self.assertEqual(a.cagri("planlayici"), 2)

                ac("adim3_workflow", "3a", "3b", "3c")
                a = Akis([plan(4)], klasor=gecici)
                metin, soru = await a.basla()
                self.assertIsNotNone(soru)
                self.assertNotIn("Planın hazır", metin)
                metin, _ = await a.yanitla(soru, "onay")
                self.assertIn("Planın hazır", metin)

            asyncio.run(f())

    def test_kural_ihlali_yalniz_planlayiciyi_tekrarlar(self):
        async def f():
            a = Akis([plan(5), plan(4)])
            metin, soru = await a.basla()
            self.assertEqual(a.cagri("planlayici"), 2)
            self.assertEqual(a.cagri("kurs_arastirmaci"), 1)
            self.assertEqual(a.cagri("proje_arastirmaci"), 1)
            ilk, ikinci = a.llm["planlayici"].istekler
            self.assertIn("KURS-SONUCU", ilk)
            self.assertIn("PROJE-SONUCU", ilk)
            self.assertIn("tampon kuralına göre", ikinci)
            self.assertIsNotNone(soru)
            self.assertNotIn("Planın hazır", metin)

            metin, _ = await a.yanitla(soru, "onay")
            self.assertIn("Planın hazır", metin)
            self.assertEqual(a.cagri("planlayici"), 2)

        asyncio.run(f())

    def test_kullanici_revize_isterse_tekrar_onay_sorulur(self):
        async def f():
            a = Akis([plan(4), plan(3)])
            _, soru = await a.basla()
            _, soru2 = await a.yanitla(soru, "2. haftaya video ekle")
            self.assertIsNotNone(soru2)
            self.assertNotEqual(soru.id, soru2.id)
            self.assertIn("video ekle", a.llm["planlayici"].istekler[1])
            self.assertEqual(a.cagri("kurs_arastirmaci"), 1)
            metin, _ = await a.yanitla(soru2, "Onay")
            self.assertIn("Planın hazır", metin)

        asyncio.run(f())

    def test_dongu_sinirli(self):
        async def f():
            a = Akis([plan(5)])
            metin, soru = await a.basla()
            self.assertIn("3 düzeltmeye rağmen", metin)
            self.assertIsNone(soru)
            self.assertEqual(a.cagri("planlayici"), 4)

        asyncio.run(f())


if __name__ == "__main__":
    unittest.main()
