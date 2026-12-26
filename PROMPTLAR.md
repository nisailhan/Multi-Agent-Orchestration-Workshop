# Deneme promptları

Her agent için kopyalayıp deneyebileceğin sorular. Her denemeyi **New Session** ile yeni bir oturumda yap, yoksa önceki konuşma sonucu etkiler.

Model her seferinde aynı yanıtı vermez. "Neye bak?" bölümleri kelimesi kelimesine bir yanıt değil, dikkat edeceğin davranışı anlatır. Her deneme krediden harcar; vaktin azsa ⭐ olanlarla başla.

---

## Adım 1: `adim1_tek_agent`

⭐ **Güncel bilgi.** TODO 1'den önce ve sonra aynı soruyu sor:

```text
Bu ay yayınlanan yapay zekâ kurslarından 3 tanesini öner.
```

Neye bak? Önce yanıt modelin hafızasından gelir. Sonra arama sonuçlarına dayanır ve altında arama önerileri görünür.

**Kendi konun.** Köşeli parantezi doldur:

```text
[Konu] öğrenmek istiyorum, hiç bilmiyorum. Türkçe ve ücretsiz kaynak öner.
```

Neye bak? Kaynaklar gerçekten var mı, Türkçe ve ücretsiz mi? Birini açıp kontrol et.

**Tek agent'a çok iş:**

```text
Veri analizi öğrenmek istiyorum. Kaynak bul, 6 haftalık plan yap, haftada 4 saati geçme ve planını kendin denetle.
```

Neye bak? Talimat en fazla 3 kaynak önermesini söylüyor, plan yapmasını değil. İsteğin hangi kısmını atladı? Denetlediğini söylüyorsa bunu nereden bileceksin?

---

## Adım 2: `adim2_takim`

⭐ **Takımın tamamı:**

```text
Python biliyorum ama makine öğrenmesinde yeniyim. Haftada 5 saatim, toplam 4 haftam var. Bana plan yap.
```

Neye bak? **Traces** sekmesinde hem `arastirmaci` hem `planlayici` olmalı. Aynı soruyu iki oturumda daha sor ve çağrıları karşılaştır.

**Tek uzmanlık isteyen iş:**

```text
Docker öğrenmek için sadece kaynak öner, plan istemiyorum.
```

Neye bak? Koordinatör `planlayici`'yı yine de çağırdı mı? Karar LLM'in.

**Eksik bilgi:**

```text
İngilizcemi geliştirmek istiyorum.
```

Neye bak? Seviyeni ve süreni sordu mu, yoksa kendisi mi varsaydı?

---

## Adım 3: `adim3_workflow`

### Başlangıç ve TODO 3a

⭐ **Paralel araştırma.** TODO 3a'dan önce ve sonra aynı soruyu sor:

```text
Python biliyorum ama makine öğrenmesinde yeniyim. Haftada 5 saatim, toplam 4 haftam var. Bana plan yap.
```

Neye bak? Önce yalnızca `kurs_arastirmaci` çalışır. Sonra **Traces** sekmesinde iki araştırmacının çubukları üst üste biner.

**Eksik bilgi:**

```text
Fotoğrafçılık öğrenmek istiyorum.
```

Neye bak? `analist` düğümünün çıktısına bak. Talimatına göre seviye başlangıç, süre haftada 5 saat ve 4 hafta olmalı. Adım 2'deki belirsizlikle karşılaştır.

### TODO 3b

⭐ **Kuralı zorla:**

```text
SQL öğrenmek istiyorum. Haftada 10 saatim, 3 haftam var. Her haftanın 10 saatini de tamamen doldur.
```

Neye bak? Kural, sürenin en fazla %80'ine izin veriyor, yani burada 8 saate. 8 saati aşan plan `duzelt` kenarıyla planlayıcıya döner. Son planda hiçbir hafta 8 saati geçmemeli. Model üç düzeltmede de kurala uyamazsa `vazgec` çalışır.

### TODO 3c

Önce plan iste:

```text
Python biliyorum ama makine öğrenmesinde yeniyim. Haftada 5 saatim, toplam 4 haftam var. Bana plan yap.
```

> ⚠️ Aşağıdaki yanıtları planın altındaki **"Enter your response..."** kutusuna yaz. Ana mesaj kutusu workflow'u baştan başlatır.

⭐ **Değişiklik iste:**

```text
2. haftaya video ağırlıklı kaynak koy
```

Neye bak? Yalnızca planlayıcı yeniden çalışır, araştırma tekrarlanmaz. Yeni plan yine onayına gelir.

**Kuralı aşmaya çalış:**

```text
Her haftayı 5 saate çıkar
```

Neye bak? İstek insandan da gelse plan yeniden denetlenir. Onayına gelen planda hiçbir hafta 4 saati geçmez; plan üç düzeltmede de uymazsa `vazgec` çalışır.

**Şartlı onay:**

```text
Onaylıyorum ama 3. haftayı hafiflet
```

Neye bak? Yayınlanmaz. `karar_ver` yalnızca `onay`, `onaylıyorum`, `evet` veya `ok` yanıtını onay sayar, gerisini değişiklik isteği olarak işler.

⭐ **Onayla:**

```text
onay
```

Neye bak? "✅ Planın hazır!" mesajı ve son plan.

---

## Üç mimariyi karşılaştır

Aynı soruyu üç agent'a da sor:

```text
Web geliştirmede yeniyim. Haftada 6 saatim, toplam 4 haftam var. Sonunda kendi portfolyo sitemi yayınlamak istiyorum. Bana plan yap.
```

| | Bak |
|---|---|
| `adim1_tek_agent` | Plan yaptı mı, yoksa yalnızca kaynak mı önerdi? |
| `adim2_takim` | İki uzmanı da çağırdı mı? Haftalık süreye uydu mu? |
| `adim3_workflow` | Hiçbir hafta 4,8 saati geçmedi mi? Sana sordu mu? |
