#!/usr/bin/env bash
# Adım 3'ü Cloud Run'a yayınlar. Kullanım: ./deploy.sh [agent-klasörü]
set -euo pipefail
cd "$(dirname "$0")"
command -v gcloud >/dev/null || { echo "❌ gcloud bulunamadı. Bu komutu Cloud Shell'de çalıştır: https://shell.cloud.google.com" >&2; exit 1; }
[[ -f .env ]] || { echo "❌ .env yok. Önce kurulumu çalıştır: ./setup.sh" >&2; exit 1; }
source .venv/bin/activate
set -a; source .env; set +a

AGENT="${1:-agents/adim3_workflow}"
REGION="${REGION:-europe-west1}"
SERVICE=ogrenme-plani
SA="workshop-agent@${GOOGLE_CLOUD_PROJECT}.iam.gserviceaccount.com"
NUMARA="$(gcloud projects describe "$GOOGLE_CLOUD_PROJECT" --format='value(projectNumber)')"

rol_ver() { # rol_ver <üye> <rol>: yeni hesapların yayılmasını beklemek için tekrar dener
  for deneme in 1 2 3 4 5; do
    gcloud projects add-iam-policy-binding "$GOOGLE_CLOUD_PROJECT" \
      --member="serviceAccount:$1" --role="$2" --condition=None \
      --quiet >/dev/null && return 0
    [[ $deneme -lt 5 ]] && sleep 5
  done
  echo "❌ $2 rolü verilemedi" >&2; return 1
}

echo "⏳ Servis hesabı ve izinler..."
gcloud iam service-accounts describe "$SA" --project="$GOOGLE_CLOUD_PROJECT" >/dev/null 2>&1 ||
  gcloud iam service-accounts create workshop-agent --project="$GOOGLE_CLOUD_PROJECT" --display-name="Workshop agent"
# Agent çalışırken: yalnızca Gemini çağırma ve trace yazma.
rol_ver "$SA" roles/aiplatform.user
rol_ver "$SA" roles/cloudtrace.agent
# Kaynak koddan imaj derlemek için.
rol_ver "${NUMARA}-compute@developer.gserviceaccount.com" roles/cloudbuild.builds.builder

echo "⏳ Yayınlanıyor (3-6 dakika)..."
# max-instances=1: oturumlar bellekte tutuluyor. İkinci bir instance açılırsa
# onay bekleyen workflow bulunamaz. Aynı zamanda maliyet sınırı.
adk deploy cloud_run \
  --project="$GOOGLE_CLOUD_PROJECT" --region="$REGION" \
  --service_name="$SERVICE" --with_ui --trace_to_cloud \
  --env="GOOGLE_CLOUD_LOCATION=global" --env="MODEL=$MODEL" \
  "$AGENT" \
  -- --allow-unauthenticated --max-instances=1 --memory=1Gi \
  --service-account="$SA" --quiet

URL="$(gcloud run services describe "$SERVICE" --region="$REGION" \
  --project="$GOOGLE_CLOUD_PROJECT" --format='value(status.url)')"
echo; echo "🎉 Yayında: $URL"
echo "⚠️  Bu adres herkese açık ve senin kredini kullanır. İşin bitince: ./cleanup.sh"
