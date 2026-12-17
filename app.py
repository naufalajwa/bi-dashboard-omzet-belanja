import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# KONFIGURASI HALAMAN & TEMA KEDAI AJIB
# ==========================================
st.set_page_config(page_title="Dashboard BI - Kedai Ajib", layout="wide")

# Palet warna sesuai spanduk Kedai Ajib
C_BG = "#1C110B"        # Cokelat sangat tua (background)
C_CARD = "#2A1A12"      # Cokelat kartu
C_BORDER = "#4A2E1F"    # Border cokelat terang
C_PRIMARY = "#E66822"   # Oranye bara
C_GOLD = "#F5A623"      # Kuning keemasan
C_RUST = "#B84A24"      # Cokelat kemerahan
C_CREAM = "#FAF3E8"     # Krem teks
C_MUTED = "#C9B7A6"     # Krem redup
C_GREEN = "#4CAF50"     # Aksen positif

st.markdown(f"""
<style>
    /* Background utama */
    .stApp {{
        background-color: {C_BG};
        color: {C_CREAM};
    }}
    
    /* Header & teks */
    h1, h2, h3, h4 {{
        color: {C_CREAM} !important;
        font-family: 'Segoe UI', sans-serif;
    }}
    p, span, label, .stMarkdown {{
        color: {C_CREAM};
    }}
    
    /* Banner Branding */
    .brand-banner {{
        background: linear-gradient(90deg, {C_RUST} 0%, {C_PRIMARY} 55%, {C_GOLD} 100%);
        padding: 22px 28px;
        border-radius: 14px;
        margin-bottom: 20px;
        box-shadow: 0 4px 18px rgba(0,0,0,0.45);
    }}
    .brand-title {{
        font-size: 2.1rem;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0;
        letter-spacing: 1px;
    }}
    .brand-tagline {{
        font-size: 1rem;
        color: #FFF3E0;
        margin-top: 4px;
        font-style: italic;
    }}
    .brand-meta {{
        font-size: 0.85rem;
        color: #FFE0B2;
        margin-top: 8px;
    }}
    
    /* Metric Card */
    [data-testid="stMetric"] {{
        background-color: {C_CARD};
        border: 1px solid {C_BORDER};
        border-left: 5px solid {C_PRIMARY};
        border-radius: 10px;
        padding: 14px 18px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    }}
    [data-testid="stMetricLabel"] {{
        color: {C_GOLD} !important;
        font-weight: 600;
    }}
    [data-testid="stMetricValue"] {{
        color: {C_CREAM} !important;
    }}
    
    /* Kotak Insight */
    .insight-box {{
        background: linear-gradient(135deg, #2E1B10 0%, #3A2114 100%);
        border: 1px solid {C_GOLD};
        border-left: 6px solid {C_GOLD};
        border-radius: 10px;
        padding: 14px 18px;
        margin: 12px 0 20px 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.35);
    }}
    .insight-title {{
        color: {C_GOLD};
        font-weight: 700;
        font-size: 0.95rem;
        margin-bottom: 4px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }}
    .insight-text {{
        color: {C_CREAM};
        font-size: 0.95rem;
        line-height: 1.5;
        margin: 0;
    }}
    
    /* Catatan / Info Box */
    .note-box {{
        background-color: #26170F;
        border-left: 4px solid {C_PRIMARY};
        border-radius: 8px;
        padding: 10px 14px;
        color: {C_MUTED};
        font-size: 0.88rem;
        margin-bottom: 14px;
    }}
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        border-bottom: 2px solid {C_BORDER};
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: {C_CARD};
        color: {C_MUTED};
        border-radius: 8px 8px 0 0;
        padding: 10px 20px;
        font-weight: 600;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: {C_PRIMARY} !important;
        color: #FFFFFF !important;
    }}
</style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER BRANDING KEDAI AJIB
# ==========================================
st.markdown("""
<div class="brand-banner">
    <div class="brand-title">🍛 KEDAI AJIB — Business Intelligence Dashboard</div>
    <div class="brand-tagline">"Ayam Penyet Enak, Harga Bersahabat! Dijamin Nagih!"</div>
    <div class="brand-meta">
        📍 Nglayang, RW.010, Demakan, Kec. Mojolaban, Kabupaten Sukoharjo &nbsp;|&nbsp; 
        📞 +62 812-4989-9338 &nbsp;|&nbsp; 
        📷 @kedaiajib_
    </div>
</div>
""", unsafe_allow_html=True)

# Helper untuk menampilkan kotak insight
def tampilkan_insight(judul, teks):
    st.markdown(f"""
    <div class="insight-box">
        <div class="insight-title">💡 Insight — {judul}</div>
        <p class="insight-text">{teks}</p>
    </div>
    """, unsafe_allow_html=True)

# Helper format angka
def format_angka(angka):
    return f"{angka:,.0f}".replace(",", ".")

# Helper tema Plotly
def style_plotly(fig, height=350):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=C_CREAM),
        xaxis=dict(gridcolor="#3A251A", linecolor=C_BORDER),
        yaxis=dict(gridcolor="#3A251A", linecolor=C_BORDER),
        margin=dict(l=10, r=15, t=35, b=15),
    )
    return fig

# ==========================================
# LOAD DATA WAREHOUSE
# ==========================================
file = Path(__file__).parent / "Data_Warehouse.xlsx"

@st.cache_data
def load_data():
    dim = pd.read_excel(file, sheet_name="dim_data")
    omzet = pd.read_excel(file, sheet_name="fact_omzet")
    belanja = pd.read_excel(file, sheet_name="fact_belanja")

    dim.columns = [c.strip().lower().replace(" ", "_") for c in dim.columns]
    omzet.columns = [c.strip().lower().replace(" ", "_").replace("__", "_") for c in omzet.columns]
    belanja.columns = [c.strip().lower().replace(" ", "_") for c in belanja.columns]

    for c in omzet.columns:
        if "total_omset" in c:
            omzet = omzet.rename(columns={c: "total_omset_perhari"})

    dim["tanggal"] = pd.to_datetime(dim["tanggal"])
    omzet["tanggal"] = pd.to_datetime(omzet["tanggal"])
    belanja["tanggal"] = pd.to_datetime(belanja["tanggal"])

    hari_id = {
        "Monday": "Senin", "Tuesday": "Selasa", "Wednesday": "Rabu",
        "Thursday": "Kamis", "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu"
    }
    bulan_id = {
        "January": "Januari", "February": "Februari", "March": "Maret",
        "April": "April", "May": "Mei", "June": "Juni", "July": "Juli",
        "August": "Agustus", "September": "September", "October": "Oktober",
        "November": "November", "December": "Desember"
    }
    dim["hari"] = dim["hari"].map(hari_id).fillna(dim["hari"])
    dim["bulan"] = dim["bulan"].map(bulan_id).fillna(dim["bulan"])

    omzet = omzet.merge(dim, on="tanggal", how="left", validate="many_to_one")
    belanja = belanja.merge(dim, on="tanggal", how="left", validate="many_to_one")

    # Normalisasi item belanja agar tidak terpecah
    def rapikan_item(item):
        i = str(item).strip().lower()
        if i.startswith("ayam"):
            return "Ayam"
        if "telur" in i or i == "ig":
            return "Telur"
        if i.startswith("minyak"):
            return "Minyak"
        if "tahu" in i or "tempe" in i:
            return "Tempe & Tahu"
        return str(item).strip().title()

    belanja["item_rapi"] = belanja["item"].apply(rapikan_item)
    return omzet, belanja

data_omzet, data_belanja = load_data()

urutan_bulan = ["Juli", "Agustus", "September", "Oktober", "November", "Desember"]
urutan_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
palet = [C_PRIMARY, C_GOLD, C_RUST, "#D98A4E", "#8C5230"]

tab1, tab2 = st.tabs(["📈 Analisis Omzet (Juli–Desember)", "🛒 Analisis Belanja (April)"])

# ==========================================
# TAB 1: OMZET
# ==========================================
with tab1:
    st.markdown("""
    <div class="note-box">
        <b>Catatan Data:</b> Data omzet tersedia Juli–Desember 2026, namun Desember baru sampai tanggal 7. 
        Karena itu, selain total bulanan, disajikan juga <b>rata-rata omzet per hari aktif</b> agar perbandingan tetap adil.
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    pilih_bulan = col1.selectbox(
        "Pilih Bulan",
        ["Semua"] + [b for b in urutan_bulan if b in data_omzet["bulan"].unique()],
        key="f_bulan_omzet"
    )
    pilih_hari = col2.selectbox(
        "Pilih Hari",
        ["Semua"] + [h for h in urutan_hari if h in data_omzet["hari"].unique()],
        key="f_hari_omzet"
    )

    df = data_omzet.copy()
    if pilih_bulan != "Semua":
        df = df[df["bulan"] == pilih_bulan]
    if pilih_hari != "Semua":
        df = df[df["hari"] == pilih_hari]

    total_omzet = df["total_omset_perhari"].sum()
    total_transaksi = df["jumlah_pembelian"].sum()
    total_qris = df["qris"].sum()
    hari_aktif = (df["total_omset_perhari"] > 0).sum()
    aov = total_omzet / total_transaksi if total_transaksi > 0 else 0
    pct_qris = (total_qris / total_omzet * 100) if total_omzet > 0 else 0
    avg_harian = total_omzet / hari_aktif if hari_aktif > 0 else 0

    # SECTION 1: KPI
    st.subheader("1. Ringkasan Kinerja Penjualan")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Omzet", f"Rp {format_angka(total_omzet)}")
    c2.metric("Total Transaksi", f"{format_angka(total_transaksi)} pembelian")
    c3.metric("Rata-rata / Transaksi (AOV)", f"Rp {format_angka(aov)}")
    c4.metric("Porsi QRIS", f"{pct_qris:.1f}%")

    tampilkan_insight(
        "Ringkasan Omzet",
        f"Pada filter saat ini, Kedai Ajib mencatat total omzet <b>Rp {format_angka(total_omzet)}</b> "
        f"dari <b>{format_angka(total_transaksi)} transaksi</b> ({hari_aktif} hari aktif, rata-rata "
        f"<b>Rp {format_angka(avg_harian)}/hari</b>). Rata-rata sekali pelanggan belanja adalah "
        f"<b>Rp {format_angka(aov)}</b>, dengan porsi pembayaran QRIS sebesar <b>{pct_qris:.1f}%</b>."
    )

    # Agregasi bulanan
    bulanan = df.groupby("bulan", as_index=False).agg(
        total_omzet=("total_omset_perhari", "sum"),
        jumlah_transaksi=("jumlah_pembelian", "sum"),
        hari_aktif=("total_omset_perhari", lambda x: (x > 0).sum()),
        qris=("qris", "sum")
    )
    bulanan["bulan"] = pd.Categorical(bulanan["bulan"], categories=urutan_bulan, ordered=True)
    bulanan = bulanan.sort_values("bulan")
    bulanan["omzet_juta"] = bulanan["total_omzet"] / 1_000_000
    bulanan["avg_harian_juta"] = bulanan.apply(
        lambda r: r["total_omzet"] / r["hari_aktif"] / 1_000_000 if r["hari_aktif"] > 0 else 0, axis=1
    )
    bulanan["pct_qris"] = bulanan.apply(
        lambda r: (r["qris"] / r["total_omzet"] * 100) if r["total_omzet"] > 0 else 0, axis=1
    )

    # SECTION 2: TREN BULANAN
    st.subheader("2. Tren Omzet Bulanan & Rata-rata Harian")
    col1, col2 = st.columns(2)
    with col1:
        fig1 = px.line(bulanan, x="bulan", y="omzet_juta", markers=True, text="omzet_juta",
                       title="Total Omzet per Bulan (Juta Rupiah)")
        fig1.update_traces(line_color=C_PRIMARY, fill="tozeroy",
                           fillcolor="rgba(230,104,34,0.18)",
                           texttemplate="%{text:.1f} jt", textposition="top center")
        fig1.update_layout(yaxis_title="Juta Rupiah", xaxis_title=None, yaxis_rangemode="tozero")
        st.plotly_chart(style_plotly(fig1), use_container_width=True)

    with col2:
        fig2 = px.bar(bulanan, x="bulan", y="avg_harian_juta", text="avg_harian_juta",
                      title="Rata-rata Omzet per Hari Aktif (Juta Rupiah)")
        fig2.update_traces(marker_color=C_GOLD, texttemplate="%{text:.2f} jt", textposition="outside")
        fig2.update_layout(yaxis_title="Juta Rupiah", xaxis_title=None, yaxis_rangemode="tozero")
        st.plotly_chart(style_plotly(fig2), use_container_width=True)

    if len(bulanan) > 0:
        top_bulan = bulanan.sort_values("avg_harian_juta", ascending=False).iloc[0]
        low_bulan = bulanan.sort_values("avg_harian_juta", ascending=True).iloc[0]
        tampilkan_insight(
            "Tren Bulanan",
            f"Jika diukur dari rata-rata per hari aktif (agar adil terhadap bulan berjalan), performa tertinggi "
            f"terjadi pada <b>{top_bulan['bulan']}</b> (Rp {top_bulan['avg_harian_juta']:.2f} juta/hari), "
            f"sedangkan terendah di <b>{low_bulan['bulan']}</b> (Rp {low_bulan['avg_harian_juta']:.2f} juta/hari). "
            f"Grafik batang rata-rata harian lebih jujur dibanding total mentah karena Desember baru berjalan 7 hari."
        )

    # SECTION 3: HARI RAMAI & PEMBAYARAN
    st.subheader("3. Pola Hari Ramai & Pergeseran Pembayaran")
    per_hari = df.groupby("hari", as_index=False)["total_omset_perhari"].sum()
    per_hari["hari"] = pd.Categorical(per_hari["hari"], categories=urutan_hari, ordered=True)
    per_hari = per_hari.sort_values("hari")
    per_hari["omzet_juta"] = per_hari["total_omset_perhari"] / 1_000_000

    col1, col2 = st.columns(2)
    with col1:
        fig3 = px.bar(per_hari, x="hari", y="omzet_juta", text="omzet_juta",
                      title="Total Omzet Berdasarkan Hari dalam Seminggu")
        fig3.update_traces(marker_color=C_RUST, texttemplate="%{text:.1f} jt", textposition="outside")
        fig3.update_layout(yaxis_title="Juta Rupiah", xaxis_title=None, yaxis_rangemode="tozero")
        st.plotly_chart(style_plotly(fig3), use_container_width=True)

    with col2:
        fig4 = px.line(bulanan, x="bulan", y="pct_qris", markers=True, text="pct_qris",
                       title="Porsi Pembayaran QRIS per Bulan (%)")
        fig4.update_traces(line_color=C_GOLD, texttemplate="%{text:.1f}%", textposition="top center")
        fig4.update_layout(yaxis_title="% dari Omzet", xaxis_title=None, yaxis_range=[0, 100])
        st.plotly_chart(style_plotly(fig4), use_container_width=True)

    if len(per_hari) > 0:
        hari_top = per_hari.sort_values("omzet_juta", ascending=False).iloc[0]
        hari_low = per_hari.sort_values("omzet_juta", ascending=True).iloc[0]
        tampilkan_insight(
            "Hari Ramai & Pembayaran",
            f"Hari paling ramai adalah <b>{hari_top['hari']}</b> (total Rp {hari_top['omzet_juta']:.1f} juta), "
            f"sedangkan paling sepi <b>{hari_low['hari']}</b> (Rp {hari_low['omzet_juta']:.1f} juta). "
            f"Ini bisa jadi acuan jadwal persiapan bahan baku dan jadwal shift karyawan. "
            f"Sementara itu, pembayaran masih didominasi tunai (porsi QRIS {pct_qris:.1f}%); "
            f"promo kecil atau stiker QRIS di meja bisa mendorong peningkatan pembayaran non-tunai."
        )

    # SECTION 4: DETAIL
    st.subheader("4. Detail Omzet Harian")
    detail = df[["tanggal", "hari", "bulan", "jumlah_pembelian", "qris", "tunai", "total_omset_perhari"]].copy()
    detail["tanggal"] = detail["tanggal"].dt.strftime("%Y-%m-%d")
    detail.columns = ["Tanggal", "Hari", "Bulan", "Jumlah Pembelian", "QRIS (Rp)", "Tunai (Rp)", "Total Omzet (Rp)"]
    for col in ["QRIS (Rp)", "Tunai (Rp)", "Total Omzet (Rp)"]:
        detail[col] = detail[col].map(format_angka)
    st.dataframe(detail, hide_index=True, use_container_width=True)

# ==========================================
# TAB 2: BELANJA
# ==========================================
with tab2:
    st.markdown("""
    <div class="note-box">
        <b>Catatan Data:</b> Data belanja tersedia 11–30 April 2026 sesuai catatan sumber (tanggal 1–10 tidak tercatat). 
        Item seperti Ayam/Ayam filet/Ayam paha sudah digabung menjadi <b>Ayam</b> untuk analisis yang lebih akurat.
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    pilih_kategori = col1.selectbox(
        "Pilih Kategori",
        ["Semua"] + sorted(data_belanja["kategori"].dropna().unique().tolist()),
        key="f_kat_belanja"
    )
    pilih_hari = col2.selectbox(
        "Pilih Hari",
        ["Semua"] + [h for h in urutan_hari if h in data_belanja["hari"].unique()],
        key="f_hari_belanja"
    )

    dfb = data_belanja.copy()
    if pilih_kategori != "Semua":
        dfb = dfb[dfb["kategori"] == pilih_kategori]
    if pilih_hari != "Semua":
        dfb = dfb[dfb["hari"] == pilih_hari]

    total_belanja = dfb["nominal_pengeluaran"].sum()
    non_op = dfb[dfb["kategori"] == "Non-Operasional"]["nominal_pengeluaran"].sum()
    pct_non_op = (non_op / total_belanja * 100) if total_belanja > 0 else 0

    # SECTION 1: KPI BELANJA
    st.subheader("1. Ringkasan Pengeluaran Operasional")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Pengeluaran", f"Rp {format_angka(total_belanja)}")
    c2.metric("Jumlah Baris Item", f"{len(dfb)} transaksi belanja")
    c3.metric("Porsi Non-Operasional", f"{pct_non_op:.1f}%")

    per_item = dfb.groupby("item_rapi", as_index=False).agg(
        total=("nominal_pengeluaran", "sum"),
        frekuensi=("nominal_pengeluaran", "count")
    ).sort_values("total", ascending=False)

    if len(per_item) > 0:
        item_top = per_item.iloc[0]
        item_sering = per_item.sort_values("frekuensi", ascending=False).iloc[0]
        tampilkan_insight(
            "Ringkasan Belanja",
            f"Total pengeluaran pada filter ini adalah <b>Rp {format_angka(total_belanja)}</b>. "
            f"Pos terbesar berasal dari <b>{item_top['item_rapi']}</b> (Rp {format_angka(item_top['total'])}), "
            f"sedangkan item yang paling sering dibeli adalah <b>{item_sering['item_rapi']}</b> "
            f"({item_sering['frekuensi']} kali). Pengeluaran non-operasional hanya <b>{pct_non_op:.1f}%</b>, "
            f"menandakan modal utama memang terserap ke bahan baku."
        )

    # SECTION 2: TOP ITEM & KATEGORI
    st.subheader("2. Komposisi Pengeluaran: Bahan Baku & Kategori")
    top10 = per_item.head(10).copy()
    top10["juta"] = top10["total"] / 1_000_000

    per_kat = dfb.groupby("kategori", as_index=False)["nominal_pengeluaran"].sum()

    col1, col2 = st.columns(2)
    with col1:
        fig5 = px.bar(top10, x="juta", y="item_rapi", orientation="h", text="juta",
                      title="Top 10 Item Pengeluaran Terbesar (Juta Rupiah)")
        fig5.update_traces(marker_color=C_PRIMARY, texttemplate="%{text:.2f} jt", textposition="outside")
        fig5.update_layout(
            xaxis_title="Juta Rupiah", yaxis_title=None,
            yaxis={"categoryorder": "total ascending"}
        )
        st.plotly_chart(style_plotly(fig5, height=380), use_container_width=True)

    with col2:
        fig6 = px.pie(per_kat, names="kategori", values="nominal_pengeluaran",
                      title="Proporsi Operasional vs Non-Operasional",
                      color="kategori",
                      color_discrete_sequence=[C_PRIMARY, C_GOLD])
        fig6.update_traces(textinfo="label+percent")
        st.plotly_chart(style_plotly(fig6, height=380), use_container_width=True)

    if len(top10) > 0:
        tiga_besar = top10.head(3)["item_rapi"].tolist()
        tampilkan_insight(
            "Bahan Baku & Kategori",
            f"Tiga pos pengeluaran terbesar adalah <b>{', '.join(tiga_besar)}</b>. "
            f"Fokus negosiasi harga atau pembelian grosir pada item-item ini berpotensi menghemat biaya paling besar. "
            f"Proporsi belanja non-operasional yang kecil ({pct_non_op:.1f}%) menunjukkan pengeluaran masih terkendali "
            f"untuk kebutuhan dapur."
        )

    # SECTION 3: NON-OPERASIONAL
    st.subheader("3. Pengawasan Pengeluaran Non-Operasional")
    non_op_df = dfb[dfb["kategori"] == "Non-Operasional"][["tanggal", "item", "nominal_pengeluaran"]].copy()
    if len(non_op_df) > 0:
        non_op_df["tanggal"] = non_op_df["tanggal"].dt.strftime("%Y-%m-%d")
        non_op_df.columns = ["Tanggal", "Item Non-Operasional", "Nominal (Rp)"]
        non_op_df["Nominal (Rp)"] = non_op_df["Nominal (Rp)"].map(format_angka)
        st.dataframe(non_op_df, hide_index=True, use_container_width=True)
        tampilkan_insight(
            "Kontrol Non-Operasional",
            f"Tercatat {len(non_op_df)} transaksi non-operasional (seperti jajan/kas) dengan total "
            f"<b>Rp {format_angka(non_op)}</b>. Meskipun persentasenya kecil, pemisahan ini penting agar pemilik "
            f"bisa memantau kebocoran kas kecil di luar bahan baku."
        )
    else:
        st.info("Tidak ada pengeluaran non-operasional pada filter yang dipilih.")

    # SECTION 4: DETAIL
    st.subheader("4. Detail Pengeluaran Harian")
    detailb = dfb[["tanggal", "hari", "bulan", "item", "kategori", "nominal_pengeluaran"]].copy()
    detailb["tanggal"] = detailb["tanggal"].dt.strftime("%Y-%m-%d")
    detailb.columns = ["Tanggal", "Hari", "Bulan", "Item", "Kategori", "Nominal (Rp)"]
    detailb["Nominal (Rp)"] = detailb["Nominal (Rp)"].map(format_angka)
    st.dataframe(detailb, hide_index=True, use_container_width=True)