"""Projenin Gemini'yi çağırabildiğini tek bir küçük istekle doğrular."""

import os
import sys

from dotenv import load_dotenv
from google import genai

load_dotenv()
model = os.environ["MODEL"]
try:
    yanit = genai.Client().models.generate_content(
        model=model, contents="Yalnızca 'merhaba' yaz."
    )
except Exception as e:  # noqa: BLE001  (katılımcıya kısa hata göster)
    print(f"❌ {model}: {str(e)[:300]}")
    sys.exit(1)
print(f"✅ {model} yanıt verdi: {(yanit.text or '').strip()}")
