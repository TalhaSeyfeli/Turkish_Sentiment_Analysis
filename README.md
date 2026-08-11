# 🇹🇷 Türkçe Duygu Analizi (Turkish Sentiment Analysis)

Bu proje, Türkçe metinler üzerinde 3 sınıflı duygu analizi (**Pozitif**, **Negatif**, **Nötr**) gerçekleştirmek üzere eğitilmiş bir Doğal Dil İşleme (NLP) modelini ve bu modeli kullanan, **ChromaDB** vektör önbellekleme (semantic caching) destekli modern bir **FastAPI** web uygulamasını içerir.

---

## 🚀 Ortam Kurulumu & Gereksinimler

Projeyi yerelinizde çalıştırmak için bir sanal ortam (virtual environment) oluşturup gerekli bağımlılıkları yükleyin:

```bash
# 1. Sanal ortam oluşturma
python -m venv venv

# 2. Sanal ortamı aktif etme (Windows)
.\venv\Scripts\activate
# (Linux/macOS için: source venv/bin/activate)

# 3. Tüm gereksinimleri yükleme (Model eğitimi, Veri bilimi kütüphaneleri ve Web API)
pip install -r requirements.txt
```

---

## 🧠 Model Eğitimi (`main.ipynb`)

Model eğitimi ve veri hazırlığı için [`main.ipynb`](main.ipynb) notebook dosyası kullanılır.

* **Nasıl Çalıştırılır?** 
  * Jupyter Notebook, JupyterLab veya VS Code ile [`main.ipynb`](main.ipynb) dosyasını açın.
  * **"Run All" (Tüm Satırları Çalıştır)** seçeneğini seçin.
  * Notebook sırasıyla veri kümesini işleyecek, modeli eğitecek, metrikleri hesaplayacak ve eğitilmiş ağırlıkları otomatik olarak `./Model` klasörüne kaydedecektir.

---

## 📊 Eğitim & Değerlendirme Sonuçları (Evaluation Metrics)

### Eğitim Süreci (Training & Validation)

| Step | Training Loss | Validation Loss | Accuracy | F1 |
| :--- | :--- | :--- | :--- | :--- |
| **375** | 0.705577 | 0.541121 | 0.776000 | 0.779279 |
| **750** | 0.435421 | 0.467862 | 0.805333 | 0.807121 |
| **1125** | 0.308162 | 0.494283 | 0.810000 | 0.810343 |
| **1500** | 0.196333 | 0.586853 | 0.808000 | 0.807554 |
| **1875** | 0.141206 | 0.635639 | 0.810667 | 0.809518 |

### Test Verisi Performansı
* 🎯 **Test Accuracy:** `0.8013` (%80.13)
* 🎯 **Test Macro F1:** `0.8014` (%80.14)

### 📈 Karmaşıklık Matrisi (Confusion Matrix)
Test kümesi üzerindeki tahminlerin sınıf bazlı dağılımı:

<img src="confusing_matrix.png" alt="Confusion Matrix" width="500">

### 🔍 Manuel Tahmin Testleri (Manual Prediction Results)
Notebook'un en son hücresinde 20 adet rastgele ve zorlu Türkçe test cümlesi ile model çıktısı (etiket ve güven skoru) doğrulanmıştır.

---

## 🌐 Web Arayüzü (FastAPI & Vector Cache)

Eğitilen model `./Model` klasöründen okunur. **ChromaDB** ve `sentence-transformers` entegrasyonu sayesinde girilen cümleler önbellekte aranır; %80 ve üzeri benzerlikte sonuç anında döndürülür, yeni cümleler ise modele tahmin ettirilip veritabanına eklenir.

```bash
cd web
uvicorn main:app --reload
```
Uygulamayı `http://127.0.0.1:8000` adresinden görüntüleyebilirsiniz.

> 💡 **Veritabanını Görüntüleme:** Vektör veritabanına eklenen (önbelleğe alınan) cümleleri ve model sonuçlarını terminal üzerinden incelemek isterseniz, `web` klasörü içerisindeyken `python view_db.py` komutunu çalıştırabilirsiniz.
