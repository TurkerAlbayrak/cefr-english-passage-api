# CEFR Texts API

FastAPI tabanlı, 1494 CEFR seviyeli İngilizce metin servisi.

## Kurulum

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
# Geliştirme
uvicorn main:app --reload --port 8000

# Production
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Endpointler

| Method | URL | Açıklama |
|--------|-----|----------|
| GET | `/` | API bilgisi ve istatistikler |
| GET | `/levels` | Her seviyedeki metin sayısı |
| GET | `/texts` | Tüm metinler (sayfalı) |
| GET | `/texts?level=B1` | Seviyeye göre metinler |
| GET | `/texts?level=B1&page=2&limit=10` | Sayfalama |
| GET | `/texts/{id}` | ID ile tek metin |
| GET | `/random` | Rastgele metin |
| GET | `/random?level=A2&count=5` | Seviyeye göre rastgele |

## Örnekler

```bash
# A1 seviyesinden ilk 10 metin
GET /texts?level=A1&limit=10

# B2 seviyesinden 3 rastgele metin
GET /random?level=B2&count=3

# ID=42 olan metin
GET /texts/42
```

## Seviyelerdeki Metin Sayıları

| Seviye | Metin Sayısı |
|--------|-------------|
| A1 | 288 |
| A2 | 272 |
| B1 | 205 |
| B2 | 286 |
| C1 | 241 |
| C2 | 202 |
| **Toplam** | **1494** |

## Deployment (opsiyonel)

Railway, Render veya Fly.io ile ücretsiz deploy edebilirsin.
`Procfile` içeriği:
```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```
