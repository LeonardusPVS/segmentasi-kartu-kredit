"""Konstanta, gaya, data, dan komponen HTML untuk dashboard (app.py)."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

FOLDER = Path(__file__).parent

# palet dasar dari user; warna segmen sudah diuji beda warna (termasuk buta warna)
BURGUNDY = '#4B1426'
TEAL = '#17433F'
HIJAU = '#558467'
KREM = '#EFEABB'
LATAR = '#F7F4E6'
KARTU = '#FFFDF6'
TINTA = '#2A2623'
PUDAR = '#7A736B'
GARIS = '#E6DFC4'
NETRAL = '#C9C2A8'

WARNA = {'Pengguna Pasif': '#17433F', 'Pengguna Tarik Tunai': '#B0385A', 'Pembelanja Aktif': '#6E9E7E'}
URUTAN = ['Pembelanja Aktif', 'Pengguna Tarik Tunai', 'Pengguna Pasif']
SINGKAT = {'Pembelanja Aktif': 'Aktif', 'Pengguna Tarik Tunai': 'Tarik Tunai', 'Pengguna Pasif': 'Pasif'}
IKON = {'Pembelanja Aktif': 'shopping_bag', 'Pengguna Tarik Tunai': 'payments', 'Pengguna Pasif': 'bedtime'}

STRATEGI = {
    'Pembelanja Aktif': {
        'tujuan': 'Retensi & upsell', 'prioritas': 'Tinggi',
        'poin': ['Loyalitas bertingkat: poin & cashback', 'Upgrade kartu premium + naik limit',
                 'Diskon merchant kategori favorit', 'Cicilan 0% pembelian besar'],
    },
    'Pengguna Tarik Tunai': {
        'tujuan': 'Alihkan ke belanja, kendalikan risiko', 'prioritas': 'Tinggi',
        'poin': ['Cashback khusus transaksi belanja', 'Pinjaman bunga rendah / konsolidasi utang',
                 'Pengingat jatuh tempo & simulasi bunga', 'Pantau risiko, limit tidak dinaikkan'],
    },
    'Pengguna Pasif': {
        'tujuan': 'Aktivasi penggunaan kartu', 'prioritas': 'Sedang',
        'poin': ['Reguler kecil: cashback per transaksi', 'Tidak aktif: bonus poin win-back',
                 'Nasabah baru: promo transaksi pertama', 'Promo massal berbiaya rendah'],
    },
}

LABEL = {
    'BALANCE': 'Saldo tagihan', 'BALANCE_FREQUENCY': 'Frek. saldo diperbarui', 'PURCHASES': 'Nilai pembelian',
    'INSTALLMENTS_PURCHASES': 'Pembelian cicilan', 'PURCHASES_FREQUENCY': 'Frek. pembelian',
    'ONEOFF_PURCHASES_FREQUENCY': 'Frek. sekali bayar', 'PURCHASES_TRX': 'Transaksi pembelian',
    'CASH_ADVANCE': 'Nilai tarik tunai', 'CASH_ADVANCE_FREQUENCY': 'Frek. tarik tunai', 'PAYMENTS': 'Total pembayaran',
    'MINIMUM_PAYMENTS': 'Pembayaran minimum', 'PRC_FULL_PAYMENT': 'Proporsi lunas penuh',
    'CREDIT_LIMIT': 'Limit kredit', 'TENURE': 'Lama berlangganan',
}
KOLOM_FREKUENSI = ['BALANCE_FREQUENCY', 'PURCHASES_FREQUENCY', 'ONEOFF_PURCHASES_FREQUENCY',
                   'CASH_ADVANCE_FREQUENCY', 'PRC_FULL_PAYMENT']

CSS = f"""
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,500,1,0" rel="stylesheet">
<style>
.stApp {{ background: {LATAR}; }}
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"], footer {{ display: none !important; }}
.block-container {{ padding: 0.7rem 1.4rem 0.4rem 1.4rem !important; max-width: 100% !important; }}
[data-testid="stVerticalBlock"] {{ gap: 0.55rem; }}
[data-testid="stHorizontalBlock"] {{ gap: 0.65rem; }}
h1, h2, h3, h4, p, li, label, span, div {{ color: {TINTA}; }}
.ms {{ font-family: 'Material Symbols Rounded'; font-weight: normal; font-style: normal; line-height: 1;
       display: inline-block; font-feature-settings: 'liga'; -webkit-font-feature-settings: 'liga'; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ background: {KARTU}; border-color: {GARIS} !important;
       border-radius: 14px !important; box-shadow: 0 1px 2px rgba(75,20,38,0.05); }}
[data-testid="stElementContainer"]:has(.stPlotlyChart) {{ margin-top: -4px; }}
button[kind="primary"] p, button[kind="primaryFormSubmit"] p {{ color: #FFFFFF !important; font-weight: 700; }}
[data-testid="stMultiSelect"] span[role="group"] span {{ color: #FFFFFF !important; }}
[data-testid="stWidgetLabel"] p {{ font-size: 0.78rem !important; color: {PUDAR} !important; font-weight: 600; }}
[data-testid="stNumberInput"] input {{ padding-top: 4px; padding-bottom: 4px; }}

.st-key-header {{ background: linear-gradient(100deg, {BURGUNDY} 0%, #6A2238 100%); border-radius: 14px;
       padding: 12px 20px 14px 20px; }}
.st-key-header p.judul {{ font-size: 1.45rem; font-weight: 800; line-height: 1.1; margin: 0; color: #FFFFFF !important; }}
.st-key-header p.subjudul {{ font-size: 0.8rem; margin: 4px 0 0 0; line-height: 1.2; color: {KREM} !important; opacity: 0.9; }}
.st-key-header button {{ border-radius: 999px; border: 1px solid rgba(239,234,187,0.55); background: transparent;
       min-height: 34px; padding: 2px 12px; }}
.st-key-header button p {{ color: {KREM} !important; font-weight: 600; font-size: 0.85rem; }}
.st-key-header button[kind="primary"], .st-key-header button[kind="segmented_controlActive"] {{ background: {KREM};
       border-color: {KREM}; }}
.st-key-header button[kind="primary"] p, .st-key-header button[kind="segmented_controlActive"] p {{
       color: {BURGUNDY} !important; }}
.st-key-header [data-testid="stWidgetLabel"] {{ display: none; }}
.st-key-header button[data-variant="segmented_control"] {{ border-radius: 999px !important; margin: 0 4px;
       min-width: 120px; border: 1px solid rgba(239,234,187,0.55) !important; background: transparent; }}
.st-key-header button[data-variant="segmented_control"][aria-checked="true"] {{ background: {KREM} !important; }}
.st-key-header button[data-variant="segmented_control"][aria-checked="true"] p {{ color: {BURGUNDY} !important; }}
.st-key-header [data-testid="stButtonGroup"] > div, .st-key-header [data-testid="stButtonGroup"] div[role="radiogroup"] {{
       border: none !important; background: transparent !important; justify-content: center; }}

.kpi {{ background: {KARTU}; border: 1px solid {GARIS}; border-radius: 14px; padding: 10px 14px;
        display: flex; gap: 12px; align-items: center; height: 76px; }}
.kpi .ikon {{ width: 42px; height: 42px; border-radius: 12px; display: flex; align-items: center;
        justify-content: center; flex-shrink: 0; }}
.kpi .ikon .ms {{ font-size: 24px; color: #FFFFFF; }}
.kpi .lbl {{ font-size: 0.74rem; font-weight: 700; color: {PUDAR}; line-height: 1.1; }}
.kpi .nilai {{ font-size: 1.5rem; font-weight: 800; color: {TINTA}; line-height: 1.15; }}
.kpi .nilai small {{ font-size: 0.85rem; font-weight: 700; color: {PUDAR}; }}
.kpi .ket {{ font-size: 0.7rem; color: {PUDAR}; line-height: 1.1; }}

.panel {{ font-size: 0.95rem; font-weight: 800; color: {TINTA}; display: flex; align-items: center;
        justify-content: space-between; }}
.panel .no {{ display: inline-flex; width: 21px; height: 21px; border-radius: 50%; background: {BURGUNDY};
        color: {KREM}; font-size: 0.72rem; align-items: center; justify-content: center; margin-right: 7px; }}
.panel .tag {{ font-size: 0.7rem; font-weight: 600; color: {PUDAR}; }}
.kesimpulan {{ background: {BURGUNDY}; border-radius: 12px; padding: 9px 16px; font-size: 0.86rem; }}
.kesimpulan, .kesimpulan b, .kesimpulan span {{ color: #FFFFFF !important; }}
.kesimpulan .tag {{ background: {KREM}; color: {BURGUNDY} !important; font-weight: 800; border-radius: 999px;
        padding: 1px 9px; margin-right: 8px; font-size: 0.76rem; }}
.chip {{ display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; }}

.skor {{ display: grid; grid-template-columns: 1.1fr 1fr 1fr; gap: 6px 8px; align-items: center; }}
.skor .h {{ font-size: 0.72rem; color: {PUDAR}; font-weight: 700; }}
.skor .m {{ font-size: 0.85rem; font-weight: 700; }}
.skor .v {{ font-size: 1.45rem; font-weight: 800; line-height: 1.1; }}
.skor .v.pudar {{ color: {PUDAR}; }}
.mini {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-top: 10px; }}
.mini div.k {{ background: #F3EFDC; border-radius: 10px; padding: 6px 8px; }}
.mini .a {{ font-size: 1.1rem; font-weight: 800; }}
.mini .b {{ font-size: 0.68rem; color: {PUDAR}; }}

.strategi {{ margin: 0; padding: 0; list-style: none; }}
.strategi li {{ font-size: 0.86rem; padding: 6px 8px; margin-bottom: 5px; background: #F3EFDC; border-radius: 9px;
        display: flex; gap: 8px; align-items: center; }}
.strategi li .ms {{ font-size: 18px; color: {BURGUNDY}; }}
.pita {{ display: flex; gap: 8px; margin: 4px 0 8px 0; }}
.pita div {{ flex: 1; border-radius: 10px; padding: 6px 10px; background: #F3EFDC; }}
.pita .b {{ font-size: 0.68rem; color: {PUDAR}; font-weight: 700; }}
.pita .a {{ font-size: 0.92rem; font-weight: 800; }}

.tabel {{ width: 100%; border-collapse: collapse; font-size: 0.8rem; }}
.tabel th {{ text-align: right; color: {PUDAR}; font-weight: 700; border-bottom: 1px solid {GARIS}; padding: 4px 6px; }}
.tabel th:first-child, .tabel td:first-child {{ text-align: left; }}
.tabel td {{ text-align: right; padding: 5px 6px; border-bottom: 1px solid #EFE9D3; }}

.hasil .lbl {{ font-size: 0.74rem; color: {PUDAR}; font-weight: 700; }}
.hasil .nilai {{ font-size: 1.8rem; font-weight: 800; line-height: 1.15; display: flex; align-items: center; }}
.hasil .nilai .chip {{ width: 16px; height: 16px; border-radius: 4px; margin-right: 10px; }}
.jarak {{ display: grid; grid-template-columns: 90px 1fr 46px; gap: 4px 8px; align-items: center; margin-top: 8px;
        font-size: 0.78rem; }}
.jarak .bar {{ height: 10px; border-radius: 5px; }}
.jarak .n {{ text-align: right; font-weight: 700; }}
</style>
"""


# ---------- format angka indonesia ----------
def angka(x, des=0):
    teks = f'{x:,.{des}f}'
    return teks.replace(',', '#').replace('.', ',').replace('#', '.')


def persen(x, des=1):
    return angka(x * 100, des) + '%'


def campur(hex_warna, frac):
    """campur warna dengan putih; frac 0 = warna asli, 1 = putih"""
    r, g, b = (int(hex_warna[i:i + 2], 16) for i in (1, 3, 5))
    r, g, b = (round(c + (255 - c) * frac) for c in (r, g, b))
    return f'#{r:02X}{g:02X}{b:02X}'


# ---------- data dan model ----------
@st.cache_resource
def muat_model():
    return joblib.load(FOLDER / 'model_segmentasi.joblib')


@st.cache_data
def muat_data():
    return pd.read_excel(FOLDER / 'dataset_credit_bersih.xlsx')


@st.cache_data
def siapkan(_data, _paket):
    kolom = _paket['kolom_model']
    nama = _paket['nama_segmen']
    X_std = pd.DataFrame(_paket['scaler'].transform(_data[kolom]), columns=kolom)
    X_pca = _paket['pca'].transform(X_std)
    profil_z = X_std.groupby(_data['SEGMEN'].values).mean().T[URUTAN]
    pusat = pd.DataFrame(_paket['kmeans'].cluster_centers_, columns=kolom, index=[nama[i] for i in range(len(nama))])
    pusat_pca = _paket['pca'].transform(pusat)
    sub = _paket['label_sub_segmen'].reindex(_data['CUST_ID'].values).map(_paket['nama_sub_segmen']).values

    # batas wilayah cluster pada bidang pca: grid 2d dipetakan balik ke 14 fitur lalu diprediksi k-means
    x0, x1 = np.percentile(X_pca[:, 0], [0.2, 99.8])
    y0, y1 = np.percentile(X_pca[:, 1], [0.2, 99.8])
    gx = np.linspace(x0 - 0.4, x1 + 0.4, 220)
    gy = np.linspace(y0 - 0.4, y1 + 0.4, 220)
    xx, yy = np.meshgrid(gx, gy)
    balik = pd.DataFrame(_paket['pca'].inverse_transform(np.c_[xx.ravel(), yy.ravel()]), columns=kolom)
    label_grid = _paket['kmeans'].predict(balik).reshape(xx.shape)
    grid = {'x': gx, 'y': gy, 'label': label_grid}
    return X_std, X_pca, profil_z, pusat, pusat_pca, sub, grid


# ---------- komponen html ----------
def kpi(ikon, label, nilai, ket='', warna=BURGUNDY):
    st.markdown(f'<div class="kpi"><div class="ikon" style="background:{warna}"><span class="ms">{ikon}</span></div>'
                f'<div><div class="lbl">{label}</div><div class="nilai">{nilai}</div><div class="ket">{ket}</div>'
                f'</div></div>', unsafe_allow_html=True)


def judul_panel(no, judul, tag=''):
    st.markdown(f'<div class="panel"><span><span class="no">{no}</span>{judul}</span>'
                f'<span class="tag">{tag}</span></div>', unsafe_allow_html=True)


def chip(seg):
    return f'<span class="chip" style="background:{WARNA[seg]}"></span>'


def daftar_strategi(seg):
    ikon = ['star', 'trending_up', 'storefront', 'percent'] if seg == 'Pembelanja Aktif' else \
        ['redeem', 'account_balance', 'notifications', 'shield'] if seg == 'Pengguna Tarik Tunai' else \
        ['repeat', 'restart_alt', 'person_add', 'campaign']
    return '<ul class="strategi">' + ''.join(
        f'<li><span class="ms">{i}</span>{p}</li>' for i, p in zip(ikon, STRATEGI[seg]['poin'])) + '</ul>'


def pindah(ke):
    st.session_state['halaman'] = ke


HALAMAN = ['Ringkasan', 'Strategi', 'Simulator']


def header(judul, subjudul, tengah=None):
    """header burgundy; tengah = fungsi untuk mengisi kolom tengah (misalnya pemilih segmen)"""
    with st.container(key='header'):
        kiri, mid, *tombol = st.columns([2.6, 2.2, 0.8, 0.8, 0.8], vertical_alignment='center')
        kiri.markdown(f'<p class="judul">{judul}</p><p class="subjudul">{subjudul}</p>', unsafe_allow_html=True)
        if tengah is not None:
            with mid:
                tengah()
        for i, (kol, nama) in enumerate(zip(tombol, HALAMAN)):
            kol.button(nama, key=f'nav_{i}', width='stretch', on_click=pindah, args=(i,),
                       type='primary' if st.session_state['halaman'] == i else 'secondary')


def kesimpulan(teks, ke, label):
    kiri, kanan = st.columns([6, 1], vertical_alignment='center')
    kiri.markdown(f'<div class="kesimpulan"><span class="tag">Kesimpulan</span>{teks}</div>', unsafe_allow_html=True)
    kanan.button(label, key=f'lanjut_{ke}', type='primary', width='stretch', on_click=pindah, args=(ke,))
