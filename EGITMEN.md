# Eğitmen rehberi

## Tek cümlelik hikâye

> Akışa ne zaman LLM, ne zaman kod, ne zaman insan karar vermeli?

Üç adım aynı problemi (kişisel öğrenme planı) çözer. Katılımcı mimarinin neyi değiştirdiğini aynı soruyla karşılaştırır.

## Akış (2 saat 15 dakika)

| Dakika | Bölüm | Not |
|---|---|---|
| 0-10 | Açılış ve canlı demo | Bitmiş sistemi göster: `duzelt` döngüsü ve onay |
| 10-30 | Kredi ve proje | En riskli bölüm, aşağıya bak |
| 30-40 | Kurulum | `setup.sh` çalışırken agent kavramını anlat |
| 40-55 | Adım 1: tek agent | Araçsız ve araçlı yanıtı yan yana göster |
| 55-70 | Adım 2: takım | Salondan farklı trace'ler iste |
| 70-80 | Mola | Geride kalanları yakala |
| 80-110 | Adım 3: graph | 3a, 3b, 3c için onar dakika |
| 110-125 | Yayın | `deploy.sh` çalışırken güvenlik ve maliyet |
| 125-135 | Temizlik, sorular | Temizliği salonda yaptır |

**90 dakikan varsa:** Adım 2'yi kendin göster, molayı kaldır, yayında `cozum/` klasörünü kullan.
**3 saatin varsa:** 3c'den sonra gruplara `nodes.py`'ye kendi kurallarını yazdır.

## Hazırlık

**1-2 hafta önce**

- [ ] Krediyi verenden öğren: talep penceresi ne zaman açılıyor, kredi **kaç saat** geçerli, kişi başı tutar ve kişi sınırı ne?
- [ ] Linki bir Gmail hesabıyla **You're all set!** ekranına kadar dene. Aynı hesabın etkinlikte yeniden kredi alıp alamayacağını sor.
- [ ] Repo linkinin gizli pencerede açıldığını kontrol et: https://github.com/nisailhan/Multi-Agent-Orchestration-Workshop
- [ ] Kredinin açtığı `gdp-event-...` projesinde, süre dolmadan bütün codelab'i uygula ve süreleri not al.
- [ ] Katılımcılara yaz: kişisel Gmail, telefon ve bilgisayar getirsinler. **Krediyi önceden almasınlar**, süresi workshop'tan önce bitebilir.

**Bir gün önce**

- [ ] `./setup.sh` ve `./deploy.sh cozum/adim3_workflow` çalışıyor mu? Kredi bitince faturalandırma kapandığı için bu yayına ertesi gün güvenme. Açılış demosunu etkinlik sabahı yayınla ya da kaydı göster.
- [ ] Demonun ekran kaydını al. İnternet giderse bunu göster.
- [ ] Kredi ve repo linklerini QR kod olarak slayta koy.

**Etkinlikte:** 15-20 kişiye bir yardımcı iyi olur. Yardımcıları ilk 40 dakikaya yoğunlaştır.

## Anlatım notları

**TODO'lar.** Katılımcı kod yazmıyor, hazır blokların yorumunu kaldırıyor. Her TODO'dan önce "Bu blok açılınca ne değişecek?" diye sor, sonra açtır. Böylece yalnızca kısayola basıp geçmezler.

**Adım 1.** "Araç vermediğimizde model bilmediğini söylemeyebilir." Yanıtın araştırmaya mı, hafızaya mı dayandığını sor.

**Adım 2.** İlk workshop'taki yapı `sub_agents` ile konuşmayı devrediyordu. Burada `AgentTool` var: koordinatör kontrolü bırakmadan uzmanı çağırıp sonucu geri alıyor. Google Arama'yı ayrı bir agent'a koymak da araç karışmasını önlüyor.

**Adım 3a.** Paralellik bekleme süresini azaltır, token maliyetini azaltmaz.

**Adım 3b.** En önemli an. `5 > 4` karşılaştırması için LLM'e para ödemeye gerek yok. DevFest demosundaki otel limitiyle aynı fikir: yalnızca hatalı adım tekrarlanır, geçerli araştırma korunur.

**Adım 3c.** "Agent e-posta gönderse veya ödeme yapsa bu düğüm nerede dururdu?"

**Yayın.** Ortak soru: "Bu üretime hazır mı?" Hayır. ADK arayüzü geliştirme içindir. Gerçek üründe kimlik doğrulama, kalıcı oturum ve değerlendirme gerekir.

## Maliyet

Varsayılan model `gemini-3.5-flash-lite`: 1M token için 0,30 $ girdi, 2,50 $ çıktı (Vertex AI fiyat sayfası, Aralık 2026).

| Kalem | Kişi başı tahmin |
|---|---|
| Bir Adım 3 çalıştırması (~15 bin girdi, ~8 bin çıktı token varsayımı) | ~0,025 $ |
| Workshop boyunca ~20 çalıştırma | ~0,50 $ |
| Google Arama | Gemini 3 ailesinde ayda ilk 5.000 sorgu ücretsiz, sonrası 1.000 sorgu için 14 $ |

Token sayıları varsayımdır. Kendi provandan sonra Billing raporundaki tutarla değiştir. Cloud Run, Cloud Build ve depolama bu tabloda yok.

Daha güçlü model denemek için: `MODEL=gemini-3.5-flash ./setup.sh`. Girdi 5 kat, çıktı 3,6 kat pahalıdır.

## Sorun giderme

| Belirti | Çözüm |
|---|---|
| Kredi alınamıyor | Talep penceresi açık mı? Kişisel Gmail ve gizli pencere kullan, sayfayı yenile |
| Proje Cloud Shell'de bulunamıyor | Cloud Shell, kredinin alındığı Gmail hesabıyla mı açık? Project ID kredi ekranından mı kopyalandı? |
| `Projede faturalandırma kapalı` | Kredi ekranında kalan süreye ve Project ID'ye bak. Süre bittiyse proje çalışmaz |
| `PERMISSION_DENIED` veya `API has not been used` | API açılması zaman alır, `./setup.sh`'i tekrar çalıştır |
| `429 RESOURCE_EXHAUSTED` | Bir dakika bekleyip tekrar dene |
| `404` model hatası | `.env`: `GOOGLE_CLOUD_LOCATION=global` olmalı |
| Web Preview 403 veriyor ya da mesaj gitmiyor | `adk web`'i `--allow_origins='*'` ile başlat, port 8000 |
| `adk: command not found` | `source ~/workshop/.venv/bin/activate` |
| `IndentationError` veya `SyntaxError` | `TODO` satırının da yorumu kalkmış ya da girinti bozulmuş. `git checkout agents` ile başa dönüp blokları yeniden aç (yaptığı diğer değişiklikler de silinir) |
| `NameError: planlayici` | Önce TODO 2a açılmalı |
| `NameError: birlestir` | TODO 3a kapalı kalmış, onu da aç |
| Kod değişikliği görünmüyor | `adk web`'i yeniden başlat, **New Session** aç |
| `onay` yazınca baştan başlıyor | Yanıt, planın altındaki kutuya yazılmalı |
| `duzelt` hiç çalışmıyor | Model şans eseri kurala uymuş. `nodes.py`'de `TAMPON_ORANI = 0.5` yap |
| Yayındaki onay "kayboldu" | Kopya yeniden başlamış, oturum bellekteydi. Yeni oturum aç |
| Cloud Shell bağlantısı koptu | Yeniden bağlan, `cd ~/workshop`, ortamı etkinleştir, `adk web`'i başlat |

**Kredisi hiç gelmeyen katılımcı:** bir komşusuyla eşleştir. Kendi projene erişim verme.

## Eski repolardan ne değişti

| Önce | Şimdi |
|---|---|
| `gemini-2.5-flash` | `gemini-3.5-flash-lite`. Eskisinin duyurulan emeklilik tarihi 20 Ekim 2026'ydı |
| Araştırmacı kaynakları hafızadan yazıyordu | Google Arama kullanıyor |
| `manual_orchestration_script.py` ile elle zincirleme | ADK 2 `Workflow` |
| Örnek uçuş ve otel verisi | Canlı arama, katılımcının kendi hedefi |
| Yerelde çalışıyordu | Cloud Run'da yayında |

## Kaynaklar

- [Kredi alma kartı akışı](https://codelabs.developers.google.com/get-started-with-antigravity-on-google-cloud)
- [ADK agent'ını Cloud Run'a yayınlama](https://codelabs.developers.google.com/codelabs/production-ready-ai-with-gc/5-deploying-agents/deploy-an-adk-agent-to-cloud-run?hl=en)
- [Model sürümleri ve emeklilik tarihleri](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versions)
- [Vertex AI fiyatları](https://cloud.google.com/vertex-ai/generative-ai/pricing)
