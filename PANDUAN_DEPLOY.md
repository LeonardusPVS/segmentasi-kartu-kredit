# Panduan Deploy Dashboard ke Streamlit Community Cloud

Repo lokal sudah siap di folder `FP_DATMIN` (branch `main`, sudah ada commit pertama). Tinggal 3 tahap.

## 1. Buat repo private di GitHub

1. Buka https://github.com/new (login dulu).
2. **Repository name:** misalnya `segmentasi-kartu-kredit`.
3. Pilih **Private**.
4. **Jangan** centang "Add a README", ".gitignore", atau "license" (repo harus kosong).
5. Klik **Create repository** dan salin URL-nya, misalnya `https://github.com/USERNAME/segmentasi-kartu-kredit.git`.

## 2. Push dari laptop

Buka PowerShell di folder `FP_DATMIN`, lalu jalankan (ganti URL dengan milik Anda):

```powershell
git remote add origin https://github.com/USERNAME/segmentasi-kartu-kredit.git
```

```powershell
git push -u origin main
```

Jika muncul jendela login GitHub, login di jendela tersebut.

## 3. Deploy di Streamlit Community Cloud

1. Buka https://share.streamlit.io dan pilih **Continue with GitHub**.
2. Karena repo **private**, izinkan Streamlit membaca repo private saat diminta
   (atau lewat menu profil → **Settings** → **Linked accounts** → GitHub → beri akses repo private).
3. Klik **Create app** → **Deploy a public app from GitHub**.
4. Isi:
   - **Repository:** `USERNAME/segmentasi-kartu-kredit`
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **App URL:** misalnya `segmentasi-kartu-kredit` (jadi `https://segmentasi-kartu-kredit.streamlit.app`)
5. Buka **Advanced settings** → **Python version: 3.13** → Save.
6. Klik **Deploy**. Build pertama sekitar 2–5 menit.

> Catatan: repo GitHub tetap private (kode tidak terlihat), tetapi **aplikasinya** harus bisa dibuka dosen.
> Setelah deploy, buka menu **Share** di pojok kanan atas aplikasi dan pastikan
> "Who can view this app" = **This app is public and searchable** (atau public lewat link).

## Jika build gagal

Buka **Manage app** (pojok kanan bawah) → salin log error terakhir dan kirim ke Claude.
Penyebab paling umum: versi library di `requirements.txt` belum tersedia untuk versi Python di Cloud.

## Setelah berhasil

Kirim link aplikasi ke Claude untuk dibuatkan `link_dashboard.txt`, lalu tempel link yang sama di PPT.

## Update dashboard di kemudian hari

```powershell
git add -A
```

```powershell
git commit -m "Perbarui dashboard"
```

```powershell
git push
```

Streamlit Cloud otomatis memperbarui aplikasi setelah push.
