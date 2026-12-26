# Google Cloud'da Multi-Agent Workshop

ADK 2 ile kişisel öğrenme planı hazırlayan bir agent takımı kurup Cloud Run'da yayınlıyoruz. Süre: 2 saat 15 dakika. Ön koşul: temel Python ve kişisel bir Gmail hesabı.

| Dosya | Kimin için |
|---|---|
| [CODELAB.md](CODELAB.md) | Katılımcı: adım adım uygulama |
| [PROMPTLAR.md](PROMPTLAR.md) | Katılımcı: her agent için deneme promptları |
| `agents/` | Başlangıç kodu. Katılımcı TODO'ların altındaki satırların yorumunu kaldırır; bu haliyle de çalışır |
| `cozum/` | Tamamlanmış kod |
| `setup.sh`, `deploy.sh`, `cleanup.sh` | Kurulum, yayın, temizlik |
| `tests/` | API anahtarı gerektirmeyen testler |

```bash
./setup.sh && source .venv/bin/activate
adk web agents --allow_origins='*'
```

Testler:

```bash
python -m unittest discover -s tests
```
