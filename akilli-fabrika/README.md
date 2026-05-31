# Akıllı Fabrika Analitik ve Kestirimci Bakım Platformu

Endüstriyel boya hattı ve üretim tesislerinden gelen verileri analiz eden, makine performansını izleyen, **OEE** hesaplayan, arızaları tahmin eden ve yönetime karar desteği sağlayan kurumsal seviyede bir Endüstri 4.0 platformu.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.41-red)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Proje Amacı

Bu proje, bir **Yazılım Geliştirici / Veri Analisti** pozisyonu için geliştirilmiş kapsamlı bir portfolyo projesidir. Gerçek bir fabrika ortamını simüle ederek:

- 100.000+ üretim kaydı ile veri analizi
- OEE (Overall Equipment Effectiveness) hesaplama ve raporlama
- Duruş ve kalite analizi
- Random Forest ile kestirimci bakım
- AI destekli otomatik içgörü üretimi
- Yönetici dashboard paneli

sunmaktadır.

---

## Mimari Diyagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     YÖNETİCİ PANELİ (Streamlit)                 │
│  Genel Bakış │ Üretim │ OEE │ Kalite │ Duruş │ Sağlık │ Tahmin │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP/REST
┌──────────────────────────▼──────────────────────────────────────┐
│                      API KATMANI (FastAPI)                       │
│  /api/oee │ /api/production │ /api/downtime │ /api/quality      │
│  /api/machines │ /api/predictive-maintenance │ /api/insights    │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                     SERVİS KATMANI                              │
│  OEEService │ ProductionService │ DowntimeService │ QualityService│
│  PredictiveMaintenanceService │ InsightEngine                     │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                   REPOSITORY KATMANI                              │
│  MachineRepo │ ProductionRepo │ DowntimeRepo │ MaintenanceRepo  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│              ANALİTİK & ML KATMANI                                │
│  OEECalculator │ DowntimeAnalyzer │ QualityAnalyzer               │
│  PredictiveMaintenanceModel (Random Forest)                       │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                   VERİTABANI (PostgreSQL)                         │
│  machines │ production_records │ downtime_records                │
│  operators │ maintenance_records                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Clean Architecture Katmanları

| Katman | Dizin | Görev |
|--------|-------|-------|
| API | `app/api/routes/` | HTTP endpoint tanımları |
| Service | `app/services/` | İş mantığı orchestration |
| Repository | `app/repositories/` | Veritabanı erişim soyutlaması |
| Analytics | `app/analytics/` | OEE, kalite, ML hesaplamaları |
| Models | `app/models/` | SQLAlchemy ORM modelleri |
| Schemas | `app/schemas/` | Pydantic request/response modelleri |

---

## Proje Yapısı

```
akilli-fabrika/
├── app/
│   ├── main.py                 # FastAPI giriş noktası
│   ├── config/settings.py      # Merkezi yapılandırma
│   ├── core/                   # Logging, exception handling
│   ├── db/                     # SQLAlchemy session & base
│   ├── models/                 # ORM modelleri (5 tablo)
│   ├── schemas/                # Pydantic şemaları
│   ├── repositories/           # Repository Pattern
│   ├── services/               # Service Layer
│   ├── analytics/              # OEE, kalite, ML modülleri
│   ├── api/routes/             # REST API endpointleri
│   └── data/simulation.py      # 100K veri simülasyonu
├── dashboard/
│   ├── app.py                  # Streamlit ana sayfa
│   ├── pages/                  # 6 analiz sayfası
│   └── components/             # Grafik & PDF bileşenleri
├── scripts/
│   ├── init_db.py              # Tablo oluşturma
│   ├── seed_data.py            # Veri simülasyonu
│   └── train_model.py          # ML model eğitimi
├── models/                     # Eğitilmiş ML modeli (.pkl)
├── docker-compose.yml
├── Dockerfile
├── Dockerfile.streamlit
└── requirements.txt
```

---

## Kurulum

### Gereksinimler

- Python 3.11+
- PostgreSQL 16+ (veya Docker)
- Git

### 1. Projeyi Klonlayın

```bash
git clone <repo-url>
cd akilli-fabrika
```

### 2. Sanal Ortam Oluşturun

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Ortam Değişkenlerini Ayarlayın

```bash
cp .env.example .env
# .env dosyasını düzenleyin
```

### 4. Docker ile Çalıştırma (Önerilen)

```bash
# Tüm servisleri başlat
docker-compose up -d postgres api dashboard

# Veri simülasyonu ve model eğitimi
docker-compose --profile seed up seed train
```

### 5. Manuel Kurulum

```bash
# PostgreSQL'in çalıştığından emin olun
python scripts/init_db.py
python scripts/seed_data.py
python scripts/train_model.py

# API başlat
uvicorn app.main:app --reload --port 8000

# Dashboard başlat (ayrı terminal)
streamlit run dashboard/app.py --server.port 8501
```

---

## Kullanım

| Servis | URL | Açıklama |
|--------|-----|----------|
| API | http://localhost:8000 | REST API |
| Swagger Docs | http://localhost:8000/docs | İnteraktif API dokümantasyonu |
| ReDoc | http://localhost:8000/redoc | Alternatif API docs |
| Dashboard | http://localhost:8501 | Yönetici paneli |

### API Kullanım Örnekleri

```bash
# OEE analizi
curl "http://localhost:8000/api/oee?start_date=2024-01-01T00:00:00&end_date=2024-12-31T23:59:59"

# Üretim analizi
curl "http://localhost:8000/api/production?start_date=2024-06-01T00:00:00&end_date=2024-06-30T23:59:59"

# Duruş analizi
curl "http://localhost:8000/api/downtime?start_date=2024-01-01T00:00:00&end_date=2024-12-31T23:59:59"

# Kalite analizi
curl "http://localhost:8000/api/quality?start_date=2024-01-01T00:00:00&end_date=2024-12-31T23:59:59"

# Makine listesi
curl "http://localhost:8000/api/machines"

# Arıza tahmini
curl -X POST "http://localhost:8000/api/predictive-maintenance/predict" \
  -H "Content-Type: application/json" \
  -d '{"sicaklik": 78.5, "titresim": 9.2, "enerji_tuketimi": 52.0, "calisma_suresi": 420.0}'

# AI içgörüler
curl "http://localhost:8000/api/insights?start_date=2024-01-01T00:00:00&end_date=2024-12-31T23:59:59"
```

---

## API Endpointleri

| Endpoint | Method | Açıklama |
|----------|--------|----------|
| `/api/oee` | GET | OEE analizi (günlük/haftalık/aylık/makine) |
| `/api/production` | GET | Üretim analizi ve trendler |
| `/api/downtime` | GET | Duruş analizi, heatmap |
| `/api/quality` | GET | Kalite ve hata oranı analizi |
| `/api/machines` | GET | Makine listesi |
| `/api/machines/{id}` | GET | Makine detayı |
| `/api/predictive-maintenance/predict` | POST | Tek kayıt arıza tahmini |
| `/api/predictive-maintenance/predict/batch` | POST | Toplu arıza tahmini |
| `/api/predictive-maintenance/machines` | GET | Tüm makineler için tahmin |
| `/api/predictive-maintenance/train` | POST | Modeli yeniden eğit |
| `/api/insights` | GET | AI otomatik içgörüler |

---

## Ekran Görüntüleri

> Dashboard ekran görüntülerini `docs/screenshots/` dizinine ekleyebilirsiniz.

| Sayfa | Açıklama |
|-------|----------|
| Genel Bakış | KPI kartları, OEE trendi, AI içgörüler |
| Üretim Analizi | Üretim trendleri, makine/vardiya kırılımları |
| OEE Analizi | Gauge chart, günlük/haftalık/aylık OEE |
| Kalite Analizi | Hata oranı trendleri |
| Duruş Analizi | Bar chart, heatmap, trend |
| Makine Sağlığı | Sensör verileri, risk haritası |
| Arıza Tahmini | İnteraktif ML tahmin aracı |

---

## Veritabanı Şeması

```
machines (1) ──── (N) production_records (N) ──── (1) operators
    │                        │
    │                        │
    ├── (N) downtime_records │
    │                        │
    └── (N) maintenance_records
```

### Tablolar

- **machines**: Makine bilgileri (kod, hat, tip, ideal çevrim süresi)
- **operators**: Operatör bilgileri (kod, vardiya tercihi, deneyim)
- **production_records**: Üretim kayıtları (100K+ simüle veri)
- **downtime_records**: Duruş kayıtları (neden, süre)
- **maintenance_records**: Bakım kayıtları (tip, maliyet, teknisyen)

---

## Kestirimci Bakım Modeli

- **Algoritma**: Random Forest Classifier
- **Girdiler**: sıcaklık, titreşim, enerji tüketimi, çalışma süresi
- **Çıktılar**: arıza olasılığı, risk seviyesi, bakım önerisi
- **Metrikler**: Accuracy, Precision, Recall, F1 Score, ROC-AUC

---

## Teknolojiler

| Teknoloji | Kullanım |
|-----------|----------|
| Python 3.11 | Ana programlama dili |
| FastAPI | REST API framework |
| PostgreSQL | İlişkisel veritabanı |
| SQLAlchemy | ORM |
| Pandas / NumPy | Veri analizi |
| Scikit-Learn | Makine öğrenmesi |
| Plotly | İnteraktif grafikler |
| Streamlit | Dashboard |
| Docker | Konteynerizasyon |

---

## Lisans

MIT License
