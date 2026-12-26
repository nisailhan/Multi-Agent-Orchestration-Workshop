#!/usr/bin/env bash
# deploy.sh'in oluşturduğu kaynakları siler. Projeyi silmez.
set -uo pipefail
cd "$(dirname "$0")"
command -v gcloud >/dev/null || { echo "❌ gcloud bulunamadı. Bu komutu Cloud Shell'de çalıştır: https://shell.cloud.google.com" >&2; exit 1; }
[[ -f .env ]] || { echo "❌ .env yok. Önce kurulumu çalıştır: ./setup.sh" >&2; exit 1; }
set -a; source .env; set +a
P="$GOOGLE_CLOUD_PROJECT"; REGION="${REGION:-europe-west1}"
SA="workshop-agent@${P}.iam.gserviceaccount.com"

echo "Proje: $P ($REGION). Silinecekler:"
echo "  - Cloud Run servisi: ogrenme-plani"
echo "  - Artifact Registry deposu: cloud-run-source-deploy (içindeki tüm imajlar)"
echo "  - Bucket: run-sources-${P}-${REGION} (içindeki tüm dosyalar)"
echo "  - Servis hesabı: workshop-agent"
read -r -p "Geri alınamaz. Devam? (evet/hayır) " yanit
[[ "$yanit" == "evet" ]] || { echo "Vazgeçildi."; exit 0; }

HATA=0
sil() { # sil <ad> <var mı komutu> -- <silme komutu>
  local ad="$1"; shift
  local kontrol=(); while [[ "$1" != "--" ]]; do kontrol+=("$1"); shift; done; shift
  if ! "${kontrol[@]}" >/dev/null 2>&1; then echo "➖ $ad bulunamadı"; return; fi
  if "$@" >/dev/null; then echo "✅ $ad silindi"; else echo "❌ $ad silinemedi"; HATA=1; fi
}
sil "Cloud Run servisi" \
  gcloud run services describe ogrenme-plani --region="$REGION" --project="$P" -- \
  gcloud run services delete ogrenme-plani --region="$REGION" --project="$P" --quiet
sil "Artifact Registry deposu" \
  gcloud artifacts repositories describe cloud-run-source-deploy --location="$REGION" --project="$P" -- \
  gcloud artifacts repositories delete cloud-run-source-deploy --location="$REGION" --project="$P" --quiet
sil "Bucket" \
  gcloud storage buckets describe "gs://run-sources-${P}-${REGION}" -- \
  gcloud storage rm --recursive "gs://run-sources-${P}-${REGION}" --quiet
gcloud projects remove-iam-policy-binding "$P" --member="serviceAccount:$SA" \
  --role=roles/aiplatform.user --condition=None --quiet >/dev/null 2>&1
gcloud projects remove-iam-policy-binding "$P" --member="serviceAccount:$SA" \
  --role=roles/cloudtrace.agent --condition=None --quiet >/dev/null 2>&1
sil "Servis hesabı" \
  gcloud iam service-accounts describe "$SA" --project="$P" -- \
  gcloud iam service-accounts delete "$SA" --project="$P" --quiet

echo
echo "Proje, sen silene kadar hesabında kalır. Kredinin açtığı workshop projesiyse silebilirsin:"
echo "  gcloud projects delete $P"
exit $HATA
