"""Dashboard segmentasi nasabah kartu kredit (Streamlit + Plotly), tata letak horizontal 1920x1080.

Jalankan: python -m streamlit run app.py
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import tampilan as tp

H = 852  # tinggi area konten (px) agar satu halaman muat 1920x1080
HURUF = dict(family='Source Sans Pro, sans-serif', color=tp.TINTA, size=12)


# ======================= grafik =======================
def gaya(fig, tinggi, legenda=False, kiri=8):
    fig.update_layout(height=tinggi, margin=dict(l=kiri, r=8, t=8, b=8), paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(0,0,0,0)', font=HURUF, showlegend=legenda, separators=',.',
                      hoverlabel=dict(bgcolor=tp.KARTU, bordercolor=tp.GARIS, font=HURUF))
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=tp.GARIS, tickfont=dict(color=tp.PUDAR, size=11))
    fig.update_yaxes(showgrid=False, zeroline=False, linecolor=tp.GARIS, tickfont=dict(color=tp.TINTA, size=11))
    return fig


def tampil(fig):
    st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})


def donut_segmen(ukuran, tinggi):
    fig = go.Figure(go.Pie(
        labels=ukuran.index, values=ukuran.values, hole=0.66, sort=False, direction='clockwise',
        marker=dict(colors=[tp.WARNA[s] for s in ukuran.index], line=dict(color=tp.KARTU, width=3)),
        texttemplate='<b>%{percent:.1%}</b>', textposition='inside', insidetextfont=dict(color='#FFFFFF', size=13),
        hovertemplate='%{label}<br>%{value:,.0f} nasabah<extra></extra>'))
    fig.add_annotation(text=f'<b>{tp.angka(ukuran.sum())}</b>', showarrow=False, y=0.53, yref='paper',
                       font=dict(size=30, color=tp.TINTA))
    fig.add_annotation(text='nasabah', showarrow=False, y=0.42, yref='paper', font=dict(size=13, color=tp.PUDAR))
    fig = gaya(fig, tinggi, legenda=True)
    fig.update_layout(legend=dict(orientation='h', y=-0.02, x=0.5, xanchor='center', yanchor='top',
                                  font=dict(size=11)))
    return fig


def sebaran_pca(X_pca, segmen, grid, pusat_pca, nama, rasio, tinggi, titik=None, sorot=None):
    gx, gy, lab = grid['x'], grid['y'], grid['label']
    warna_id = [tp.WARNA[nama[i]] for i in range(3)]
    skala = [[0, tp.campur(warna_id[0], 0.86)], [1 / 3, tp.campur(warna_id[0], 0.86)],
             [1 / 3, tp.campur(warna_id[1], 0.86)], [2 / 3, tp.campur(warna_id[1], 0.86)],
             [2 / 3, tp.campur(warna_id[2], 0.86)], [1, tp.campur(warna_id[2], 0.86)]]
    fig = go.Figure(go.Heatmap(x=gx, y=gy, z=lab, zmin=-0.5, zmax=2.5, colorscale=skala, showscale=False,
                               hoverinfo='skip'))
    for seg in tp.URUTAN:
        m = segmen == seg
        fig.add_trace(go.Scatter(x=X_pca[m, 0], y=X_pca[m, 1], mode='markers', name=tp.SINGKAT[seg],
                                 marker=dict(size=4, color=tp.WARNA[seg] if sorot in (None, seg) else '#CFC8B0',
                                             opacity=0.55 if sorot in (None, seg) else 0.3),
                                 hovertemplate=seg + '<extra></extra>'))
    # garis batas antar cluster
    for i in range(3):
        fig.add_trace(go.Contour(x=gx, y=gy, z=(lab == i).astype(int), showscale=False, hoverinfo='skip',
                                 contours=dict(start=0.5, end=0.5, size=1, coloring='lines'),
                                 colorscale=[[0, tp.TINTA], [1, tp.TINTA]], line=dict(width=2.2),
                                 showlegend=False))
    # pusat cluster
    fig.add_trace(go.Scatter(
        x=pusat_pca[:, 0], y=pusat_pca[:, 1], mode='markers+text', showlegend=False,
        text=[f'<b>{tp.SINGKAT[nama[i]]}</b>' for i in range(3)], textposition='top center',
        textfont=dict(color=tp.TINTA, size=12),
        marker=dict(symbol='circle', size=13, color=warna_id, line=dict(color='#FFFFFF', width=2.5)),
        hovertemplate='Pusat %{text}<extra></extra>'))
    if titik is not None:
        fig.add_trace(go.Scatter(x=[titik[0]], y=[titik[1]], mode='markers', name='Nasabah ini',
                                 marker=dict(symbol='star', size=24, color=tp.KREM, line=dict(color=tp.TINTA, width=2)),
                                 hovertemplate='Nasabah ini<extra></extra>'))
    fig.update_xaxes(range=[gx[0], gx[-1]], title=dict(text=f'PC1 · aktivitas belanja ({tp.angka(rasio[0] * 100, 1)}%)',
                                                       font=dict(size=11, color=tp.PUDAR)))
    fig.update_yaxes(range=[gy[0], gy[-1]], title=dict(text=f'PC2 · saldo & tarik tunai ({tp.angka(rasio[1] * 100, 1)}%)',
                                                       font=dict(size=11, color=tp.PUDAR)))
    fig = gaya(fig, tinggi, legenda=True)
    fig.update_layout(legend=dict(orientation='h', y=1.0, x=0, yanchor='bottom', font=dict(size=11)),
                      margin=dict(t=26))
    return fig


def median_kunci(profil, nama, tinggi):
    kolom = [('PURCHASES', 'Pembelian'), ('CASH_ADVANCE', 'Tarik tunai'), ('PAYMENTS', 'Pembayaran'),
             ('CREDIT_LIMIT', 'Limit kredit')]
    fig = make_subplots(rows=2, cols=2, subplot_titles=[k[1] for k in kolom], horizontal_spacing=0.2,
                        vertical_spacing=0.2)
    urut = [k for s in tp.URUTAN for k, v in nama.items() if v == s]
    for j, (col, _) in enumerate(kolom):
        nilai = profil.loc[col, urut].values
        fig.add_trace(go.Bar(x=nilai, y=[tp.SINGKAT[nama[k]] for k in urut], orientation='h',
                             marker=dict(color=[tp.WARNA[nama[k]] for k in urut], cornerradius=4),
                             text=[tp.angka(v) for v in nilai], textposition='outside', cliponaxis=False,
                             textfont=dict(size=11, color=tp.TINTA),
                             hovertemplate='%{y}: %{x:,.2f}<extra></extra>'), row=j // 2 + 1, col=j % 2 + 1)
        fig.update_xaxes(range=[0, max(nilai.max(), 1) * 1.45], row=j // 2 + 1, col=j % 2 + 1)
    fig = gaya(fig, tinggi)
    fig.update_xaxes(showticklabels=False, showline=False)
    fig.update_yaxes(autorange='reversed', showline=False)
    fig.update_annotations(font=dict(size=12, color=tp.PUDAR))
    fig.update_layout(bargap=0.3, margin=dict(t=24))
    return fig


def heatmap_profil(profil_z, tinggi):
    z = profil_z.values
    fig = go.Figure(go.Heatmap(
        z=z, x=[tp.SINGKAT[s] for s in profil_z.columns], y=[tp.LABEL[i] for i in profil_z.index],
        zmid=0, zmin=-1.5, zmax=1.5, xgap=3, ygap=3, showscale=False,
        colorscale=[[0, tp.TEAL], [0.5, '#F1EDDB'], [1, '#B0385A']],
        text=z, texttemplate='%{text:.2f}', textfont=dict(size=11),
        hovertemplate='%{y} · %{x}: %{z:.2f}<extra></extra>'))
    fig = gaya(fig, tinggi)
    fig.update_xaxes(side='top', showline=False, tickfont=dict(color=tp.TINTA, size=12))
    fig.update_yaxes(autorange='reversed', showline=False)
    return fig


def pembeda(z, warna, tinggi):
    z = z.sort_values()
    fig = go.Figure(go.Bar(
        x=z.values, y=[tp.LABEL[i] for i in z.index], orientation='h',
        marker=dict(color=[warna if v >= 0 else tp.NETRAL for v in z.values], cornerradius=4),
        text=[f'{v:+.2f}'.replace('.', ',') for v in z.values], textposition='outside', cliponaxis=False,
        textfont=dict(size=11), hovertemplate='%{y}: %{x:.2f}<extra></extra>'))
    kiri = min(z.values.min(), 0) * 1.45 - 0.12
    kanan = max(z.values.max(), 0) * 1.3 + 0.12
    fig.add_vline(x=0, line=dict(color=tp.PUDAR, width=1))
    fig.update_xaxes(range=[kiri, kanan], showticklabels=False, showline=False)
    fig.update_yaxes(showline=False)
    fig = gaya(fig, tinggi)
    fig.update_layout(bargap=0.28)
    return fig


def batang_sub(komposisi, warna, tinggi):
    komposisi = komposisi.sort_values()
    total = komposisi.sum()
    fig = go.Figure(go.Bar(
        x=komposisi.values, y=komposisi.index, orientation='h',
        marker=dict(color=[tp.campur(warna, 0.55 if v / total < 0.05 else 0) for v in komposisi.values], cornerradius=4),
        text=[f'<b>{tp.persen(v / total)}</b>  {tp.angka(v)}' for v in komposisi.values], textposition='outside',
        cliponaxis=False, textfont=dict(size=11), hovertemplate='%{y}: %{x:,.0f} nasabah<extra></extra>'))
    fig.update_xaxes(range=[0, komposisi.max() * 1.45], showticklabels=False, showline=False)
    fig.update_yaxes(showline=False)
    fig = gaya(fig, tinggi)
    fig.update_layout(bargap=0.32)
    return fig


def banding_nasabah(z, pusat, warna, tinggi):
    urut = pusat.sort_values().index
    label = [tp.LABEL[i] for i in urut]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=pusat[urut].values, y=label, orientation='h', name='Pusat segmen',
                         marker=dict(color=warna, cornerradius=3), hovertemplate='%{y}: %{x:.2f}<extra>Pusat</extra>'))
    fig.add_trace(go.Bar(x=z[urut].values, y=label, orientation='h', name='Nasabah ini',
                         marker=dict(color='#A89F84', cornerradius=3),
                         hovertemplate='%{y}: %{x:.2f}<extra>Nasabah</extra>'))
    fig.add_vline(x=0, line=dict(color=tp.PUDAR, width=1))
    fig.update_xaxes(showgrid=True, gridcolor='#EFE9D3', tickfont=dict(size=10))
    fig = gaya(fig, tinggi, legenda=True)
    fig.update_layout(barmode='group', bargap=0.22, bargroupgap=0.05, margin=dict(t=26),
                      legend=dict(orientation='h', y=1.0, x=0, yanchor='bottom', font=dict(size=11)))
    return fig


# ======================= halaman =======================
def halaman_ringkasan(data, paket, siap):
    X_std, X_pca, profil_z, pusat, pusat_pca, sub, grid = siap
    nama = paket['nama_segmen']
    tp.header('Siapa Nasabah Kartu Kredit Kita?',
              '8.941 nasabah · perilaku 6 bulan · K-Means k = 3 · 14 fitur · data Kaggle ccdata')
    n = len(data)
    ukuran = data['SEGMEN'].value_counts().reindex(tp.URUTAN)
    ev = paket['evaluasi']
    k = st.columns(6)
    with k[0]:
        tp.kpi('groups', 'Jumlah nasabah', tp.angka(n), 'setelah pembersihan data')
    for kol, seg in zip(k[1:4], tp.URUTAN):
        with kol:
            tp.kpi(tp.IKON[seg], seg, f'{tp.angka(ukuran[seg])} <small>{tp.persen(ukuran[seg] / n)}</small>',
                   tp.STRATEGI[seg]['tujuan'], tp.WARNA[seg])
    with k[4]:
        tp.kpi('join', 'Silhouette Score', tp.angka(ev.loc['K-Means (k=3)', 'Silhouette Score'], 3),
               f"GMM {tp.angka(ev.loc['GMM (k=3)', 'Silhouette Score'], 3)} · makin besar makin baik", tp.TEAL)
    with k[5]:
        tp.kpi('scatter_plot', 'Davies-Bouldin Index', tp.angka(ev.loc['K-Means (k=3)', 'Davies-Bouldin Index'], 3),
               f"GMM {tp.angka(ev.loc['GMM (k=3)', 'Davies-Bouldin Index'], 3)} · makin kecil makin baik", tp.TEAL)

    kiri, tengah, kanan = st.columns([1, 1.75, 1.35])
    a = 540
    with kiri:
        with st.container(border=True, height=a):
            tp.judul_panel(1, 'Porsi segmen', 'jumlah nasabah')
            tampil(donut_segmen(ukuran, a - 62))
        with st.container(border=True, height=H - a - 9):
            tp.judul_panel(2, 'Kualitas model', 'k = 3')
            sil = ev['Silhouette Score']
            dbi = ev['Davies-Bouldin Index']
            st.markdown(f"""<div class="skor" style="margin-top:8px">
                <div class="h">Model</div><div class="h">Silhouette ↑</div><div class="h">DBI ↓</div>
                <div class="m">K-Means</div><div class="v">{tp.angka(sil.iloc[0], 3)}</div><div class="v">{tp.angka(dbi.iloc[0], 3)}</div>
                <div class="m" style="color:{tp.PUDAR}">GMM</div><div class="v pudar">{tp.angka(sil.iloc[1], 3)}</div>
                <div class="v pudar">{tp.angka(dbi.iloc[1], 3)}</div></div>
                <div class="mini">
                <div class="k"><div class="a">14</div><div class="b">fitur model</div></div>
                <div class="k"><div class="a">3</div><div class="b">cluster (Elbow)</div></div>
                <div class="k"><div class="a">{tp.angka(sum(paket['pca'].explained_variance_ratio_) * 100, 1)}%</div>
                <div class="b">varians PCA 2D</div></div>
                <div class="k"><div class="a">{tp.angka(sil.iloc[0] / sil.iloc[1], 1)}×</div><div class="b">Silhouette vs GMM</div></div>
                <div class="k"><div class="a">{tp.angka((1 - dbi.iloc[0] / dbi.iloc[1]) * 100, 0)}%</div><div class="b">DBI lebih kecil</div></div>
                <div class="k"><div class="a">8</div><div class="b">baris tidak logis dihapus</div></div>
                </div>""", unsafe_allow_html=True)
    with tengah:
        with st.container(border=True, height=H):
            tp.judul_panel(3, 'Peta segmen', 'garis = batas cluster K-Means pada bidang PCA')
            tampil(sebaran_pca(X_pca, data['SEGMEN'].values, grid, pusat_pca, nama,
                               paket['pca'].explained_variance_ratio_, H - 58))
    with kanan:
        b = 380
        with st.container(border=True, height=b):
            tp.judul_panel(4, 'Median per segmen', 'nilai asli')
            tampil(median_kunci(paket['profil_median'], nama, b - 58))
        with st.container(border=True, height=H - b - 9):
            tp.judul_panel(5, 'Profil 14 fitur', 'rata-rata z · merah di atas rata-rata')
            tampil(heatmap_profil(profil_z, H - b - 9 - 58))
    tp.kesimpulan('Tiga pola penggunaan: <b>berbelanja</b>, <b>menarik tunai</b>, dan <b>pasif</b>. '
                  f'{tp.persen(ukuran["Pengguna Pasif"] / n)} nasabah masih pasif.', 1, 'Strategi →')


def halaman_strategi(data, paket, siap):
    X_std, X_pca, profil_z, pusat, pusat_pca, sub, grid = siap
    nama = paket['nama_segmen']

    def pilih():
        st.segmented_control('Segmen', tp.URUTAN, default=tp.URUTAN[0], key='seg_strategi',
                             label_visibility='collapsed', format_func=lambda s: tp.SINGKAT[s])

    tp.header('Strategi Pemasaran per Segmen', 'Profil, strategi, dan sub-segmen (K-Means 12 fitur, k = 5)', pilih)
    seg = st.session_state.get('seg_strategi') or tp.URUTAN[0]
    warna = tp.WARNA[seg]
    n = len(data)
    mask = (data['SEGMEN'] == seg).values
    id_seg = [k for k, v in nama.items() if v == seg][0]
    med = paket['profil_median'][id_seg]
    semua = paket['profil_median']['Semua nasabah']

    k = st.columns(6)
    with k[0]:
        tp.kpi(tp.IKON[seg], seg, tp.angka(mask.sum()), f'{tp.persen(mask.sum() / n)} dari nasabah', warna)
    isi = [('shopping_cart', 'Median pembelian', 'PURCHASES', 2), ('atm', 'Median tarik tunai', 'CASH_ADVANCE', 2),
           ('account_balance_wallet', 'Median pembayaran', 'PAYMENTS', 2),
           ('credit_card', 'Median limit kredit', 'CREDIT_LIMIT', 0)]
    for kol, (ikon, lbl, col, des) in zip(k[1:5], isi):
        with kol:
            tp.kpi(ikon, lbl, tp.angka(med[col], des), f'semua nasabah: {tp.angka(semua[col], des)}', tp.TEAL)
    with k[5]:
        tp.kpi('task_alt', 'Rata-rata lunas penuh', tp.persen(data.loc[mask, 'PRC_FULL_PAYMENT'].mean()),
               f"semua nasabah: {tp.persen(data['PRC_FULL_PAYMENT'].mean())}", tp.TEAL)

    kiri, tengah, kanan = st.columns([1.2, 1.15, 1.15])
    with kiri:
        with st.container(border=True, height=H):
            tp.judul_panel(1, f'Pembeda {tp.SINGKAT[seg]}', 'rata-rata z vs seluruh nasabah')
            tampil(pembeda(profil_z[seg], warna, H - 58))
    komposisi = pd.Series(sub[mask]).value_counts()
    a = 452
    with tengah:
        with st.container(border=True, height=a):
            tp.judul_panel(2, 'Sub-segmen', 'K-Means 12 fitur, k = 5')
            tampil(batang_sub(komposisi, warna, 36 + 40 * len(komposisi)))
            ps = paket['profil_median_sub']
            id_sub = {v: k for k, v in paket['nama_sub_segmen'].items()}
            baris = ''
            for s_, jml in komposisi.items():
                if jml / komposisi.sum() < 0.01:
                    continue
                m = ps[id_sub[s_]]
                baris += (f'<tr><td><b>{s_}</b></td><td>{tp.angka(m["PURCHASES"])}</td>'
                          f'<td>{tp.angka(m["CASH_ADVANCE"])}</td><td>{tp.angka(m["PAYMENTS"])}</td>'
                          f'<td>{tp.angka(m["CREDIT_LIMIT"])}</td><td>{tp.angka(m["TENURE"])}</td></tr>')
            st.markdown('<table class="tabel"><tr><th>Median sub-segmen</th><th>Beli</th><th>Tarik</th>'
                        '<th>Bayar</th><th>Limit</th><th>Tenure</th></tr>' + baris + '</table>', unsafe_allow_html=True)
        with st.container(border=True, height=H - a - 9):
            tp.judul_panel(3, f'Posisi {tp.SINGKAT[seg]} di peta', f'{tp.angka(mask.sum())} titik disorot')
            tampil(sebaran_pca(X_pca, data['SEGMEN'].values, grid, pusat_pca, nama,
                               paket['pca'].explained_variance_ratio_, H - a - 9 - 58, sorot=seg))
    with kanan:
        b = 305
        with st.container(border=True, height=b):
            info = tp.STRATEGI[seg]
            tp.judul_panel(4, 'Strategi', seg)
            st.markdown(f'<div class="pita"><div><div class="b">TUJUAN</div><div class="a">{info["tujuan"]}</div></div>'
                        f'<div style="flex:0.45"><div class="b">PRIORITAS</div><div class="a">{info["prioritas"]}</div>'
                        f'</div></div>' + tp.daftar_strategi(seg), unsafe_allow_html=True)
        with st.container(border=True, height=H - b - 9):
            tp.judul_panel(5, 'Data nasabah', f'{tp.angka(mask.sum())} baris')
            tabel = data.loc[mask, ['CUST_ID', 'BALANCE', 'PURCHASES', 'CASH_ADVANCE', 'PAYMENTS', 'CREDIT_LIMIT']]
            st.dataframe(tabel.round(2), width='stretch', height=H - b - 9 - 112, hide_index=True)
            st.download_button('Unduh CSV', tabel.to_csv(index=False).encode('utf-8'), file_name=f'{seg}.csv',
                               mime='text/csv', icon=':material/download:')
    tp.kesimpulan('Aktif → <b>retensi & upsell</b> · Tarik Tunai → <b>alihkan ke belanja</b> · '
                  'Pasif → <b>aktivasi per sub-segmen</b>.', 2, 'Simulator →')


def halaman_simulator(data, paket, siap):
    X_std, X_pca, profil_z, pusat, pusat_pca, sub, grid = siap
    nama = paket['nama_segmen']
    kolom = paket['kolom_model']
    median_awal = paket['profil_median']['Semua nasabah'][kolom]
    tp.header('Simulator Segmen Nasabah', 'Ubah perilaku nasabah, segmen dan strategi langsung diperbarui')

    def isi_form(nilai):
        for c, v in nilai.items():
            st.session_state[f'in_{c}'] = int(round(v)) if c in ('TENURE', 'PURCHASES_TRX') else float(v)

    def reset():
        isi_form(median_awal)
        st.session_state['contoh'] = None

    def pakai_contoh():
        cust = st.session_state['contoh']
        if cust:
            isi_form(data.loc[data['CUST_ID'] == cust, kolom].iloc[0])

    if 'in_BALANCE' not in st.session_state:
        isi_form(median_awal)

    H3 = H + 74
    f = 666
    kiri, tengah, kanan = st.columns([1.25, 1.2, 1.1])
    with kiri:
        with st.container(border=True, height=f):
            tp.judul_panel(1, 'Data perilaku nasabah', 'awal = median seluruh nasabah')
            c1, c2 = st.columns([2.6, 1], vertical_alignment='bottom')
            c1.selectbox('Contoh nasabah (CUST_ID)', data['CUST_ID'].tolist(), index=None, key='contoh',
                         placeholder='Pilih CUST_ID…', on_change=pakai_contoh)
            c2.button('Reset', on_click=reset, width='stretch', icon=':material/restart_alt:')
            kol = st.columns(2)
            for i, c in enumerate(kolom):
                with kol[i % 2]:
                    if c in tp.KOLOM_FREKUENSI:
                        st.number_input(tp.LABEL[c], min_value=0.0, max_value=1.0, step=0.05, key=f'in_{c}', help=c)
                    elif c == 'TENURE':
                        st.slider(tp.LABEL[c] + ' (bulan)', min_value=6, max_value=12, key=f'in_{c}', help=c)
                    elif c == 'PURCHASES_TRX':
                        st.number_input(tp.LABEL[c], min_value=0, step=1, key=f'in_{c}', help=c)
                    else:
                        st.number_input(tp.LABEL[c], min_value=0.0, step=100.0, format='%.2f', key=f'in_{c}', help=c)

    # prediksi langsung dari isian
    baru = pd.DataFrame([{c: st.session_state[f'in_{c}'] for c in kolom}])[kolom].astype(float)
    batas = paket['batas_iqr']
    for c in kolom:
        if c in batas.index:
            baru[c] = baru[c].clip(lower=batas.loc[c, 'batas_bawah'], upper=batas.loc[c, 'batas_atas'])
    X_baru = pd.DataFrame(paket['scaler'].transform(baru), columns=kolom)
    seg = nama[int(paket['kmeans'].predict(X_baru)[0])]
    jarak = pd.Series(np.linalg.norm(paket['kmeans'].cluster_centers_ - X_baru.values, axis=1),
                      index=[nama[i] for i in range(3)]).sort_values()
    titik = paket['pca'].transform(X_baru)[0]

    a = 210
    with tengah:
        with st.container(border=True, height=a):
            st.markdown(
                f'<div class="hasil"><div class="lbl">NASABAH INI MASUK SEGMEN</div>'
                f'<div class="nilai">{tp.chip(seg)}{seg}</div>'
                f'<div class="jarak">' + ''.join(
                    f'<div>{tp.SINGKAT[s]}</div><div style="background:#EFE9D3;border-radius:5px">'
                    f'<div class="bar" style="width:{min(j / jarak.max(), 1) * 100:.0f}%;background:{tp.WARNA[s]}"></div>'
                    f'</div><div class="n">{tp.angka(j, 2)}</div>' for s, j in jarak.items()) +
                f'</div><div class="lbl" style="margin-top:6px">jarak ke pusat cluster · selisih terdekat '
                f'{tp.angka(jarak.iloc[1] - jarak.iloc[0], 2)}</div></div>', unsafe_allow_html=True)
        with st.container(border=True, height=H3 - a - 9):
            tp.judul_panel(2, 'Posisi nasabah', '★ = nasabah ini')
            tampil(sebaran_pca(X_pca, data['SEGMEN'].values, grid, pusat_pca, nama,
                               paket['pca'].explained_variance_ratio_, H3 - a - 9 - 58, titik=titik))
    with kiri:
        with st.container(border=True, height=H3 - f - 9):
            tp.judul_panel(4, 'Rekomendasi', tp.STRATEGI[seg]['tujuan'])
            st.markdown(tp.daftar_strategi(seg), unsafe_allow_html=True)
    with kanan:
        with st.container(border=True, height=H3):
            tp.judul_panel(3, 'Nasabah vs pusat segmen', 'nilai z · 0 = rata-rata nasabah')
            tampil(banding_nasabah(X_baru.iloc[0], pusat.loc[seg], tp.WARNA[seg], H3 - 58))
    tp.kesimpulan('Model K-Means menempatkan nasabah baru ke segmen dan langsung memberi rekomendasi strategi.',
                  0, '← Ringkasan')


# ======================= jalankan =======================
st.set_page_config(page_title='Segmentasi Nasabah Kartu Kredit', layout='wide', initial_sidebar_state='collapsed',
                   page_icon=':material/credit_card:')
st.markdown('\n'.join(b for b in tp.CSS.splitlines() if b.strip()), unsafe_allow_html=True)
st.session_state.setdefault('halaman', 0)
paket = tp.muat_model()
data = tp.muat_data()
siap = tp.siapkan(data, paket)
[halaman_ringkasan, halaman_strategi, halaman_simulator][st.session_state['halaman']](data, paket, siap)
