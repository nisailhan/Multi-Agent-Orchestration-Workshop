# Multi-agent sistem kur ve Google Cloud'da yayınla

Bu codelab'in sonunda, öğrenmek istediğin konuyu araştıran, haftalık plan çıkaran, planı kurallara göre denetleyen ve senden onay isteyen bir agent takımın olacak. Takım kendi Google Cloud projende, herkesin açabileceği bir adreste çalışacak.

| Bölüm | Süre |
|---|---|
| 1. Krediyi al, projeyi aç | 20 dk |
| 2. Ortamı kur | 10 dk |
| 3. Tek agent | 15 dk |
| 4. Agent takımı | 15 dk |
| 5. Graph workflow | 30 dk |
| 6. Cloud Run'da yayınla | 15 dk |
| 7. Temizlik | 5 dk |

**Gerekenler:** bilgisayar, Chrome, kişisel `@gmail.com` hesabı, telefon. Bilgisayarına bir şey kurmayacaksın; her şey Cloud Shell'de çalışıyor.

> Her agent için denenecek sorular: [PROMPTLAR.md](PROMPTLAR.md)

> Takıldığın bölümde `cozum/` klasöründeki hazır kodu kullanıp devam edebilirsin.

---

## 1. Krediyi al, projeyi aç

> ⏱️ Kredi **süreli**. Eğitmen başlayın demeden alma.

1. **Gizli pencere** aç. Böylece yanlış Google hesabıyla girmezsin.
2. Eğitmenin verdiği linki aç, **kişisel Gmail** hesabınla giriş yap.
3. **Claim Credits** ekranında düğmenin altındaki koşulları oku, kabul ediyorsan **Claim Credits**'e bas.
4. **You're all set!** ekranını bekle. Projen ve faturalandırma hesabın hazır gelir, ayrıca proje oluşturma. Bu ekranda:

   | Alan | Ne işe yarar? |
   |---|---|
   | **Project ID** | Projenin kimliği, `gdp-event-` ile başlar. Yanındaki simgeyle kopyala, birazdan lazım olacak |
   | **Event credit** | Kredinin kalan süresi ve bitiş saati |
   | **Billing account** | Geçicidir, kredi tükenince ya da süresi dolunca kapanır |

5. **Open Cloud Shell**'e bas. Kredi sekmesini kapatma, Project ID'ye tekrar bakman gerekebilir.

Kredi kartı istenirse dur ve eğitmene sor.

✅ **Kontrol:** Project ID'yi kopyaladın ve Cloud Shell terminali açıldı.

---

## 2. Ortamı kur

Cloud Shell'de sırayla çalıştır. İlk komuttaki `PROJE_ID` yerine kopyaladığın Project ID'yi yaz. Terminal kapanırsa [buradan](https://shell.cloud.google.com) aynı hesapla yeniden aç.

```bash
gcloud config set project PROJE_ID
```

```bash
git clone https://github.com/nisailhan/Multi-Agent-Orchestration-Workshop.git ~/workshop && cd ~/workshop
```

```bash
./setup.sh
```

**Authorize** penceresi çıkarsa onayla. Script krediyi kontrol eder, API'leri açar, ADK'yi kurar ve Gemini'ye bir deneme isteği gönderir. Şunu görmelisin:

```text
✅ gemini-3.5-flash-lite yanıt verdi: merhaba
🎉 Hazırsın!
```

Arayüzü başlat:

```bash
source .venv/bin/activate
adk web agents --allow_origins='*'
```

Cloud Shell'in sağ üstündeki **Web Preview** düğmesinden **Change port**'u seç, `8000` yaz ve **Change and Preview**'a bas. ADK arayüzü yeni sekmede açılır.

Bu terminal arayüzü çalıştırmaya devam edecek. Komutlar için **+** ile ikinci bir terminal aç.

> **Kodu değiştirdiğinde:** ilk terminalde `Ctrl+C` ile durdur, `adk web` komutunu tekrar çalıştır ve arayüzde **New Session**'a bas.

### TODO'lar nasıl çalışıyor?

Kod yazmayacaksın. Çözümler dosyalarda yorum satırı olarak hazır; sırası gelince **yorumunu kaldıracaksın**:

1. `TODO` satırının **altındaki** `#` ile başlayan satırları seç. `TODO` satırını seçme.
2. `Ctrl` + `/` (Mac: `Cmd` + `/`) tuşlarına bas. Çalışmazsa editör menüsünden **Edit > Toggle Line Comment**'i seç.
3. Dosyayı kaydet, `adk web`'i yeniden başlat.

Yalnızca `#` işareti ve ardındaki tek boşluk silinmeli. Satırların girintisini değiştirme.

---

## 3. Tek agent

Bir agent üç parçadan oluşur: **model**, **talimat** ve **araçlar**.

1. Arayüzde `adim1_tek_agent`'ı seç ve sor:

   > Bu ay yayınlanan yapay zekâ kurslarından 3 tanesini öner.

   Agent'ın güncel bilgiye erişimi yok. Eski, belirsiz ya da uydurma kaynaklar verebilir.

2. Dosyayı aç:

   ```bash
   cloudshell edit ~/workshop/agents/adim1_tek_agent/agent.py
   ```

3. **TODO 1:** `google_search` satırının yorumunu kaldır. Sonuç:

   ```python
       tools=[
           # TODO 1: ...
           google_search,
       ],
   ```

4. Yeniden başlat ve aynı soruyu yeni oturumda sor.

✅ **Kontrol:** Yanıt artık arama sonuçlarına dayanıyor ve altında arama önerileri görünüyor.

**Daha fazla dene:** [Adım 1 promptları](PROMPTLAR.md#adım-1-adim1_tek_agent)

**Düşün:** Bu agent hem araştırıyor hem öneriyor. Bir de plan yapmasını, bütçeyi denetlemesini isteseydik talimat nasıl görünürdü?

---

## 4. Agent takımı

Tek bir agent'ı büyütmek yerine işi uzmanlara bölüyoruz. Bir **koordinatör**, diğer agent'ları araç gibi çağıracak.

```mermaid
flowchart LR
  K[Kullanıcı] --> C[koordinator]
  C -->|AgentTool| A[arastirmaci]
  C -->|AgentTool| P[planlayici]
```

`agents/adim2_takim/agent.py` dosyasını aç.

**TODO 2a:** `planlayici` bloğunun yorumunu kaldır. İkinci uzman böyle tanımlanıyor:

```python
planlayici = Agent(
    name="planlayici",
    model=MODEL,
    description="Kaynak listesinden haftalık çalışma planı çıkarır.",
    instruction=(
        "Sana verilen kaynakları ve haftalık süreyi kullanarak hafta hafta "
        "çalışma planı yaz. Her haftaya bir odak, kaynak, süre ve somut çıktı koy."
    ),
)
```

**TODO 2b:** Dosyanın sonunda, ikinci `AgentTool` satırının yorumunu kaldır. Koordinatör artık iki uzmanı da çağırabilir:

```python
    tools=[
        AgentTool(agent=arastirmaci),
        # TODO 2b: ...
        AgentTool(agent=planlayici),
    ],
```

Yeniden başlat, `adim2_takim`'ı seç ve sor:

> Python biliyorum ama makine öğrenmesinde yeniyim. Haftada 5 saatim, toplam 4 haftam var. Bana plan yap.

**Traces** sekmesini aç: hangi agent ne zaman çalıştı, ne kadar sürdü?

✅ **Kontrol:** Trace'te hem `arastirmaci` hem `planlayici` var.

**Dene:** Aynı soruyu iki ayrı oturumda daha sor. Çağrı sırası ve sayısı hep aynı mı? Burada akışa **LLM karar veriyor**. Esnek, ama her seferinde aynı yolu izleyeceğinin garantisi yok.

**Daha fazla dene:** [Adım 2 promptları](PROMPTLAR.md#adım-2-adim2_takim)

---

## 5. Graph workflow

Sıranın önemli olduğu işlerde akışı kodla tanımlarız. ADK 2'nin `Workflow` sınıfında **düğümler** agent veya Python fonksiyonu, **kenarlar** ise sıradır.

Hedef:

```mermaid
flowchart TD
  S([START]) --> AN[analist 🤖]
  AN --> KA[kurs_arastirmaci 🤖] & PA[proje_arastirmaci 🤖]
  KA & PA --> J[birlestir]
  J --> B[brief_hazirla 🐍] --> P[planlayici 🤖] --> C{plan_kontrol 🐍}
  C -->|duzelt| P
  C -->|vazgec| V[vazgec 🐍]
  C -->|uygun| O[onay_iste 👤] --> D{karar_ver 🐍}
  D -->|revize| P
  D -->|onaylandi| Y[yayinla 🐍]
```

🤖 LLM · 🐍 Python, token harcamaz · 👤 insan

`agents/adim3_workflow/` içinde üç hazır dosya var: `uzmanlar.py` (agent'lar), `nodes.py` (Python düğümleri), `schemas.py` (veri şekilleri). Sen yalnızca `agent.py` içindeki **kenarları** açacaksın.

> Üç TODO'yu sırayla aç ve öncekileri **açık bırak**. Her blok `edges` listesini yeniden tanımlıyor, Python en sondakini kullanıyor.

Önce `adim3_workflow`'u olduğu gibi çalıştır. Şimdilik düz bir çizgi.

### 3a: Paralel çalıştır

İki araştırmacı birbirini beklemek zorunda değil. `JoinNode` ikisi de bitene kadar bekler.

**TODO 3a** bloğunun yorumunu kaldır, yeniden başlat ve çalıştır:

```python
birlestir = JoinNode(name="birlestir")
edges = [
    (START, analist, (kurs_arastirmaci, proje_arastirmaci), birlestir),
    (birlestir, brief_hazirla, planlayici),
    (planlayici, yayinla),
]
```

✅ **Kontrol:** **Traces** sekmesinde iki araştırmacının çubukları üst üste biniyor.

### 3b: Planı kodla denetle

Takımın bir kuralı var: haftalık sürenin **en fazla %80'i** planlanır, kalanı tampondur. Planlayıcı bu kuralı bilmiyor. Sayısal kuralı LLM'e emanet etmek yerine Python ile denetliyoruz.

**TODO 3b** bloğunun yorumunu kaldır, yeniden başlat ve çalıştır:

```python
edges = [
    (START, analist, (kurs_arastirmaci, proje_arastirmaci), birlestir),
    (birlestir, brief_hazirla, planlayici, plan_kontrol),
    (
        plan_kontrol,
        {"uygun": yayinla, "duzelt": planlayici, "vazgec": vazgec},
    ),
]
```

`nodes.py` içindeki `plan_kontrol`'ü oku: `ctx.route` hangi kenarın seçileceğini belirliyor. `MAX_DUZELTME` ise sonsuz döngüyü, yani kredinin boşa gitmesini önlüyor.

✅ **Kontrol:** Bir olaya tıklayıp graph simgesini aç. İlk plan süreyi doldurduysa `duzelt` kenarı çalışmış olmalı. Araştırmacılar **tekrar çalışmadı**, yalnızca planlayıcı düzeltti.

### 3c: İnsana sor

`RequestInput` workflow'u durdurur ve yanıtını bekler.

**TODO 3c** bloğunun yorumunu kaldır ve yeniden başlat:

```python
edges = [
    (START, analist, (kurs_arastirmaci, proje_arastirmaci), birlestir),
    (birlestir, brief_hazirla, planlayici, plan_kontrol),
    (
        plan_kontrol,
        {"uygun": onay_iste, "duzelt": planlayici, "vazgec": vazgec},
    ),
    (onay_iste, karar_ver),
    (karar_ver, {"onaylandi": yayinla, "revize": planlayici}),
]
```

Aynı soruyu sor. Plan gelince önce bir değişiklik iste ("2. haftaya video ağırlıklı kaynak koy"), sonra `onay` yaz.

> ⚠️ Yanıtını planın altındaki **"Enter your response..."** kutusuna yaz. En alttaki ana mesaj kutusu workflow'u baştan başlatır.

✅ **Kontrol:** "Planın hazır!" mesajını gördün.

**Daha fazla dene:** [Adım 3 promptları](PROMPTLAR.md#adım-3-adim3_workflow)

### Hangisini ne zaman kullanmalı?

| | Tek agent | Koordinatör | Graph |
|---|---|---|---|
| Akışı kim belirler | Model | Model | Kod |
| Uygun olduğu iş | Tek uzmanlık | Açık uçlu, yolu belirsiz | Sırası ve kuralı belli |
| Öngörülebilirlik | Düşük | Orta | Yüksek |

---

## 6. Cloud Run'da yayınla

```bash
./deploy.sh
```

Yaklaşık 3-6 dakika sürer. Bölüm 5'i bitiremediysen hazır çözümü yayınla: `./deploy.sh cozum/adim3_workflow`

Beklerken `deploy.sh`'e bak:

- **Ayrı servis hesabı:** Agent yalnızca Gemini çağırabilir ve trace yazabilir.
- **API anahtarı yok:** Kimlik, servis hesabından geliyor. Sızdırılacak bir anahtar yok.
- **`--max-instances=1`:** Oturumlar bellekte. İkinci bir kopya açılsa onay bekleyen planı bulamazdı. Gerçek üründe kalıcı bir oturum servisi kullanılır.

✅ **Kontrol:** Çıktıdaki `https://...run.app` adresini telefonunda aç. Agent takımın yayında!

[Trace Explorer](https://console.cloud.google.com/traces/explorer)'da canlı isteklerin adımlarını görebilirsin.

> ⏱️ Kredi bitince faturalandırma kapanır, bu adresin de çalışmasını bekleme. Göstermek istiyorsan ekran görüntüsü al.

> ⚠️ Adres herkese açık. Açan herkes senin kredini kullanır ve oturumları görebilir. Kişisel bilgi yazma, adresi sosyal medyada paylaşma.

---

## 7. Temizlik

```bash
./cleanup.sh
```

Kredi bitince faturalandırma hesabı kapanır ama **proje sen silene kadar hesabında kalır**. Önce saklamak istediğin kodu ve planı indir, sonra projeyi sil. Komuttaki kimliğin `gdp-event-` ile başlayan workshop projen olduğunu kontrol et:

```bash
gcloud projects delete PROJE_ID
```

---

## Sırada ne var?

- `nodes.py` içinde `TAMPON_ORANI`'nı değiştir ya da yeni bir kural ekle.
- Üçüncü bir paralel araştırmacı ekle: topluluklar ve etkinlikler.
- Agent'ları ayrı servislere böl: [A2A ile Creative Studio codelab'i](https://codelabs.developers.google.com/ai-creative-studio-adk-a2a?hl=en)
- [ADK graph workflow belgeleri](https://adk.dev/graphs/)
