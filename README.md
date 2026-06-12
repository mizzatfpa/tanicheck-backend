# TaniCheck Backend

Backend sederhana untuk menghitung rekomendasi harga TaniCheck. Model TensorFlow.js
tetap melakukan prediksi foto di browser, kemudian frontend mengirim probabilitas
prediksi dan data transaksi ke API ini.

Backend mengambil alih logika yang sebelumnya berada di `pricing.ts`:

- normalisasi label `Bagus`, `Sedang`, dan `Busuk`
- skor kualitas
- harga wajar, tawaran awal, dan batas maksimal beli
- total harga berdasarkan jumlah pembelian
- estimasi grade A, B, dan C
- tingkat risiko, penjelasan risiko, dan alasan rekomendasi
- pesan negosiasi siap salin

## Alur

```text
Foto -> Prediksi TensorFlow.js di frontend -> POST /api/v1/recommendations
     -> Perhitungan di backend -> Hasil ditampilkan frontend
```

Backend tidak menyimpan data dan belum memiliki autentikasi karena fitur tersebut
belum dibutuhkan oleh aplikasi saat ini.

## Struktur

```text
app/
|-- features/
|   `-- recommendations/
|       |-- constants.py
|       |-- router.py
|       |-- schemas.py
|       `-- service.py
|-- config.py
`-- main.py
tests/
|-- conftest.py
`-- test_recommendations.py
```

- `router.py`: endpoint HTTP.
- `schemas.py`: validasi request dan bentuk response.
- `service.py`: logika perhitungan tanpa ketergantungan pada HTTP.
- `constants.py`: teks risiko dan alasan rekomendasi.

Fitur baru nantinya dapat ditambahkan sebagai folder baru di dalam `app/features`
tanpa mencampur tanggung jawab dengan fitur rekomendasi.

## Menjalankan API

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Buka dokumentasi interaktif di `http://localhost:8000/docs`.

## Endpoint

### `GET /health`

Memeriksa apakah API berjalan.

### `POST /api/v1/recommendations`

Contoh request:

```json
{
  "marketPrice": 20000,
  "quantityKg": 10,
  "marketLocation": "Pasar Bogor",
  "predictions": [
    { "className": "Bagus", "probability": 0.8 },
    { "className": "Sedang", "probability": 0.15 },
    { "className": "Busuk", "probability": 0.05 }
  ]
}
```

Contoh bagian response:

```json
{
  "topLabel": "Bagus",
  "topConfidence": 0.8,
  "qualityScore": 0.92,
  "fairPrice": 18500,
  "openingBid": 17500,
  "maxBuyPrice": 19000,
  "riskLevel": "Rendah",
  "negotiationMessage": "Halo, saya tertarik beli tomat sekitar 10 kg..."
}
```

`marketLocation` divalidasi sebagai konteks harga, tetapi belum memengaruhi
perhitungan karena logika TaniCheck saat ini juga belum menggunakannya.

## Quality Checks

```powershell
pytest -q
ruff check .
```

GitHub Actions menjalankan kedua pemeriksaan tersebut pada setiap push dan pull
request.
