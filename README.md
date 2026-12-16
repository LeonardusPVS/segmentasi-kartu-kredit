# Segmentasi Nasabah Kartu Kredit

Final Project Data Mining dan Visualisasi (SS234522) – Departemen Statistika ITS, 2026.

- Leonardus Putra Via Saiman – 5003241054
- Aisya Naura Nazhira – 5003241193

Clustering K-Means (k = 3, 14 fitur) pada data Kaggle `arjunbhasin2013/ccdata` (8.941 nasabah setelah dibersihkan) untuk menyusun strategi pemasaran per segmen:

| Segmen | Jumlah | Porsi |
|---|---|---|
| Pengguna Pasif | 4.826 | 54,0% |
| Pembelanja Aktif | 2.144 | 24,0% |
| Pengguna Tarik Tunai | 1.971 | 22,0% |

## Isi repo

| File | Isi |
|---|---|
| `FP_DATMIN.ipynb` | Kode analisis lengkap beserta output (input data, EDA, preprocessing, modeling, evaluasi, strategi) |
| `app.py`, `tampilan.py` | Dashboard Streamlit (3 halaman: Ringkasan, Strategi, Simulator) |
| `model_segmentasi.joblib` | Scaler, K-Means, PCA, dan profil segmen hasil notebook |
| `dataset_credit_bersih.xlsx` | Dataset bersih beserta label segmen |
| `requirements.txt`, `.streamlit/config.toml` | Library dan tema dashboard |

## Menjalankan dashboard di komputer sendiri

```bash
pip install -r requirements.txt
streamlit run app.py
```

Dashboard dirancang untuk layar 1920×1080.
