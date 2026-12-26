#!/usr/bin/env bash
# Kurulum: proje ve kredi kontrolü, API'ler, Python ortamı, .env, model testi.
# Tekrar çalıştırmak güvenlidir.
set -euo pipefail
cd "$(dirname "$0")"

hata() { echo "❌ $*" >&2; exit 1; }

PROJECT_ID="${1:-$(gcloud config get-value project 2>/dev/null || true)}"
[[ -n "$PROJECT_ID" && "$PROJECT_ID" != "(unset)" ]] ||
  hata "Proje seçili değil. Çalıştır: gcloud config set project PROJE_ID"
gcloud config set project "$PROJECT_ID" --quiet
echo "✅ Proje: $PROJECT_ID"

FATURA="$(gcloud billing projects describe "$PROJECT_ID" \
  --format='value(billingEnabled)' 2>/dev/null || echo bilinmiyor)"
case "$FATURA" in
  True|true) echo "✅ Faturalandırma bağlı" ;;
  bilinmiyor) echo "⚠️  Faturalandırma okunamadı, devam ediyorum." ;;
  *) hata "Projede faturalandırma kapalı ($PROJECT_ID). Kredi ekranındaki Project ID'yi ve kalan süreyi kontrol et." ;;
esac

echo "⏳ API'ler açılıyor (1-2 dakika)..."
gcloud services enable aiplatform.googleapis.com run.googleapis.com \
  cloudbuild.googleapis.com artifactregistry.googleapis.com \
  cloudtrace.googleapis.com --project "$PROJECT_ID"
echo "✅ API'ler açık"

PYTHON=""
for aday in python3.13 python3.12 python3.11 python3; do
  if command -v "$aday" >/dev/null &&
    "$aday" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
    PYTHON="$aday"; break
  fi
done
[[ -n "$PYTHON" ]] || hata "Python 3.11 veya üstü gerekli."
[[ -x .venv/bin/python ]] || "$PYTHON" -m venv .venv
echo "⏳ ADK kuruluyor..."
.venv/bin/python -m pip install --quiet --disable-pip-version-check -r requirements.txt
echo "✅ $(.venv/bin/adk --version)"

MODEL="${MODEL:-gemini-3.5-flash-lite}"
cat > .env <<EOF
GOOGLE_GENAI_USE_ENTERPRISE=1
GOOGLE_CLOUD_PROJECT=$PROJECT_ID
GOOGLE_CLOUD_LOCATION=global
MODEL=$MODEL
EOF
echo "✅ .env yazıldı"

if [[ -z "${CLOUD_SHELL:-}" ]] &&
  ! gcloud auth application-default print-access-token >/dev/null 2>&1; then
  hata "Yerel kimlik yok. Çalıştır: gcloud auth application-default login"
fi

echo "⏳ Gemini deneniyor..."
for deneme in 1 2 3 4; do
  if .venv/bin/python kontrol.py; then
    echo; echo "🎉 Hazırsın! Sıradaki komut: source .venv/bin/activate"
    exit 0
  fi
  [[ $deneme -lt 4 ]] && { echo "   API henüz hazır değil, 20 sn sonra tekrar..."; sleep 20; }
done
hata "Gemini'ye ulaşılamadı. Yukarıdaki hata mesajını eğitmene göster."
