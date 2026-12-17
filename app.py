import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# KONFIGURASI HALAMAN & TEMA SPANDUK KEDAI AJIB
# ==========================================
st.set_page_config(page_title="Dashboard BI - Kedai Ajib", layout="wide")

# Palet warna hangat mengikuti spanduk (bukan hitam)
C_BG_TOP = "#8C3412"       # Cokelat terakota hangat (dasar spanduk)
C_BG_BOT = "#B5481A"       # Oranye bara lembut
C_CARD = "#FFF7EC"         # Krem terang (kotak informasi spanduk)
C_CARD_ALT = "#FDEBD6"     # Krem lebih pekat
C_TEXT_DARK = "#3D1A0B"    # Cokelat tua untuk teks di kartu terang
C_TEXT_LIGHT = "#FFF8F0"   # Krem terang untuk teks di background
C_PRIMARY = "#E06319"      # Oranye tombol pesan antar
C_GOLD = "#F2B233"         # Kuning keemasan aksen
C_BORDER = "#D98B4E"       # Border hangat

BASE_DIR = Path(__file__).parent

st.markdown(f"""
<style>
    /* Background polosan hangat seperti spanduk, bukan hitam */
    .stApp {{
        background: linear-gradient(135deg, {C_BG_TOP} 0%, #9E3D16 48%, {C_BG_BOT} 100%);
        color: {C_TEXT_LIGHT};
    }}

    h1, h2, h3, h4 {{ color: {C_TEXT_LIGHT} !important; }}
    p, span, label, .stMarkdown {{ color: {C_TEXT_LIGHT}; }}

    /* Banner Branding */
    .brand-banner {{
        background: linear-gradient(90deg, #6E240B 0%, #B84718 50%, #DF6A22 100%);
        padding: 20px 26px;
        border-radius: 16px;
        margin-bottom: 18px;
        border: 2px solid {C_GOLD};
        box-shadow: 0 6px 20px rgba(0,0,0,0.28);
    }}
    .brand-sub {{
        font-size: 0.80rem;
        letter-spacing: 2px;
        color: #FFE4B5;
        font-weight: 700;
        text-transform: uppercase;
    }}
    .brand-title {{
        font-size: 2.2rem;
        font-weight: 900;
        color: #FFFFFF;
        margin: 2px 0;
        letter-spacing: 1px;
    }}
    .brand-tagline {{
        font-size: 0.98rem;
        color: #FFF3E0;
        font-style: italic;
    }}
    .brand-meta {{
        font-size: 0.83rem;
        color: #FFE0B2;
        margin-top: 8px;
    }}

    /* Kartu KPI interaktif */
    div.stButton > button {{
        width: 100%;
        background-color: {C_CARD};
        color: {C_TEXT_DARK} !important;
        border: 2px solid {C_BORDER};
        border-left: 6px solid {C_PRIMARY};
        border-radius: 12px;
        padding: 14px 16px;
        text-align: left;
        white-space: pre-line;
        font-size: 0.95rem;
        font-weight: 600;
        min-height: 92px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.15);
        transition: all 0.15s ease;
    }}
    div.stButton > button p {{
        color: {C_TEXT_DARK} !important;
    }}
    div.stButton > button:hover {{
        border-color: {C_PRIMARY};
        background-color: #FFFFFF;
        transform: translateY(-1px);
    }}

    /* Tombol aktif (dipilih) */
    div.stButton > button[kind="primary"],
    div.stButton > button[data-testid="stBaseButton-primary"] {{
        background: linear-gradient(135deg, {C_PRIMARY} 0%, #B84718 100%) !important;
        color: #FFFFFF !important;
        border: 2px solid {C_GOLD} !important;
        border-left: 6px solid #FFE08A !important;
    }}
    div.stButton > button[kind="primary"] p,
    div.stButton > button[data-testid="stBaseButton-primary"] p {{
        color: #FFFFFF !important;
    }}

    /* Panel Insight khusus di sisi kanan */
    .insight-panel {{
        background: {C_CARD};
        color: {C_TEXT_DARK};
        border: 3px solid {C_GOLD};
        border-radius: 16px;
        padding: 20px 22px;
        box-shadow: 0 6px 22px rgba(0,0,0,0.28);
        position: sticky;
        top: 20px;
    }}
    .insight-badge {{
        display: inline-block;
        background: {C_PRIMARY};
        color: #FFFFFF;
        font-size: 0.72rem;
        font-weight: 800;
        padding: 4px 12px;
        border-radius: 999px;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }}
    .insight-judul {{
        color: #7A2608;
        font-size: 1.25rem;
        font-weight: 900;
        margin-bottom: 8px;
    }}
    .insight-isi {{
        color: {C_TEXT_DARK};
        font-size: 0.96rem;
        line-height: 1.55;
        margin-bottom: 12px;
    }}
    .insight-rekomendasi {{
        background: #FDEBD6;
        border-left: 5px solid {C_PRIMARY};
        border-radius: 8px;
        padding: 10px 12px;
        font-size: 0.90rem;
        color: #4A1D0A;
        margin-bottom: 10px;
    }}
    .insight-hint {{
        color: #8A5A3B;
        font-size: 0.78rem;
        font-style: italic;
    }}

    /* Note Box */
    .note-box {{
        background: rgba(255, 247, 236, 0.92);
        border-left: 5px solid {C_PRIMARY};
        border-radius: 8px;
        padding: 10px 14px;
        color: {C_TEXT_DARK};
        font-size: 0.87rem;
        margin-bottom: 14px;
    }}
    .note-box b {{ color: #7A2608; }}

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        border-bottom: 2px solid rgba(255,255,255,0.25);
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: rgba(255, 247, 236, 0.85);
        color: {C_TEXT_DARK};
        border-radius: 10px 10px 0 0;
        padding: 10px 20px;
        font-weight: 700;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: {C_PRIMARY} !important;
        color: #FFFFFF !important;
    }}
    .stTabs [aria-selected="true"] p {{
        color: #FFFFFF !important;
    }}

    /* Selectbox label */
    .stSelectbox label {{
        color: {C_TEXT_LIGHT} !important;
        font-weight: 600;
    }}
</style>
""", unsafe_allow_html=True)

# ==========================================
# BANNER KEDAI AJIB
# ==========================================
st.markdown("""
<div class="brand-banner">
    <div class="brand-sub">WARUNG MAKAN</div>
    <div class="brand-title">KEDAI AJIB — Dashboard BI</div>
    <div class="brand-tagline">"Ayam Penyet Enak, Harga Bersahabat! Dijamin Nagih!"</div>
    <div class="brand-meta">
        📍 Nglayang, RW.010, Demakan, Kec. Mojolaban, Kabupaten Sukoharjo &nbsp;|&nbsp;
        📞 +62 812-4989-9338 &nbsp;|&nbsp; 📷 @kedaiajib_
    </div>
</div>
""", unsafe_allow_html=True)


def format_angka(angka):
    return f"{angka:,.0f}".replace(",", ".")


def style_plotly(fig, height=340):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(255,247,236,0.92)",
        plot_bgcolor="rgba(255,247,236,0.92)",
        font=dict(color=C_TEXT_DARK),
        title_font=dict(color="#7A2608", size=15),
        xaxis=dict(gridcolor="#E8CBB0", linecolor="#C98A55", tickfont=dict(color=C_TEXT_DARK)),
        yaxis=dict(gridcolor="#E8CBB0", linecolor="#C98A55", tickfont=dict(color=C_TEXT_DARK)),
        margin=dict(l=10, r=15, t=40, b=20),
    )
    return fig


def kartu_klik(label, nilai, state_key, btn_key, current_state):
    tipe = "primary" if current_state == state_key else "secondary"
    st.button(
        f"{label}\n{nilai}",
        key=btn_key,
        type=tipe,
        use_container_width=True,
        on_click=lambda: st.session_state.__setitem__(state_key.split("_")[0] + "_insight", state_key),
    )


def panel_insight(judul, isi, rekomendasi, catatan_tambahan=""):
    st.markdown(f"""
    <div class="insight-panel">
        <div class="insight-badge">💡 Panel Insight</div>
        <div class="insight-judul">{judul}</div>
        <div class="insight-isi">{isi}</div>
        <div class="insight-rekomendasi"><b>Rekomendasi:</b> {rekomendasi}</div>
        <div class="insight-hint">{catatan_tambahan or "Klik kartu KPI atau tombol bagian lain untuk mengganti insight."}</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# LOAD DATA WAREHOUSE
# ==========================================
file = BASE_DIR / "Data_Warehouse.xlsx"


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
        "Thursday": "Kamis", "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu",
    }
    bulan_id = {
        "January": "Januari", "February": "Februari", "March": "Maret",
        "April": "April", "May": "Mei", "June": "Juni", "July": "Juli",
        "August": "Agustus", "September": "September", "October": "Oktober",
        "November": "November", "December": "Desember",
    }
    dim["hari"] = dim["hari"].map(hari_id).fillna(dim["hari"])
    dim["bulan"] = dim["bulan"].map(bulan_id).fillna(dim["bulan"])

    omzet = omzet.merge(dim, on="tanggal", how="left", validate="many_to_one")
    belanja = belanja.merge(dim, on="tanggal", how="left", validate="many_to_one")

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

# Default pilihan insight terpisah per tab
if "omzet_insight" not in st.session_state:
    st.session_state["omzet_insight"] = "omzet_total"
if "belanja_insight" not in st.session_state:
    st.session_state["belanja_insight"] = "belanja_total"

urutan_bulan = ["Juli", "Agustus", "September", "Oktober", "November", "Desember"]
urutan_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

tab1, tab2 = st.tabs(["📈 Analisis Omzet (Juli–Desember)", "🛒 Analisis Belanja (April)"])

# ==========================================
# TAB 1: OMZET
# ==========================================
with tab1:
    st.markdown("""
    <div class="note-box">
        <b>Catatan Data:</b> Omzet tersedia Juli–Desember 2026, dengan Desember baru sampai 7 hari.
        Karena itu ditampilkan juga <b>rata-rata per hari aktif</b> agar perbandingan bulan tetap adil.
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    pilih_bulan = col1.selectbox(
        "Pilih Bulan",
        ["Semua"] + [b for b in urutan_bulan if b in data_omzet["bulan"].unique()],
        key="f_bulan_omzet",
    )
    pilih_hari = col2.selectbox(
        "Pilih Hari",
        ["Semua"] + [h for h in urutan_hari if h in data_omzet["hari"].unique()],
        key="f_hari_omzet",
    )

    df = data_omzet.copy()
    if pilih_bulan != "Semua":
        df = df[df["bulan"] == pilih_bulan]
    if pilih_hari != "Semua":
        df = df[df["hari"] == pilih_hari]

    total_omzet = df["total_omset_perhari"].sum()
    total_transaksi = df["jumlah_pembelian"].sum()
    total_qris = df["qris"].sum()
    total_tunai = df["tunai"].sum()
    hari_aktif = (df["total_omset_perhari"] > 0).sum()
    aov = total_omzet / total_transaksi if total_transaksi > 0 else 0
    pct_qris = (total_qris / total_omzet * 100) if total_omzet > 0 else 0
    avg_harian = total_omzet / hari_aktif if hari_aktif > 0 else 0

    bulanan = df.groupby("bulan", as_index=False).agg(
        total_omzet=("total_omset_perhari", "sum"),
        jumlah_transaksi=("jumlah_pembelian", "sum"),
        hari_aktif=("total_omset_perhari", lambda x: (x > 0).sum()),
        qris=("qris", "sum"),
    )
    if len(bulanan) > 0:
        bulanan["bulan"] = pd.Categorical(bulanan["bulan"], categories=urutan_bulan, ordered=True)
        bulanan = bulanan.sort_values("bulan")
    bulanan["omzet_juta"] = bulanan["total_omzet"] / 1_000_000
    bulanan["avg_harian_juta"] = bulanan.apply(
        lambda r: r["total_omzet"] / r["hari_aktif"] / 1_000_000 if r["hari_aktif"] > 0 else 0, axis=1
    )
    bulanan["pct_qris"] = bulanan.apply(
        lambda r: (r["qris"] / r["total_omzet"] * 100) if r["total_omzet"] > 0 else 0, axis=1
    )

    per_hari = df.groupby("hari", as_index=False)["total_omset_perhari"].sum()
    if len(per_hari) > 0:
        per_hari["hari"] = pd.Categorical(per_hari["hari"], categories=urutan_hari, ordered=True)
        per_hari = per_hari.sort_values("hari")
    per_hari["omzet_juta"] = per_hari["total_omset_perhari"] / 1_000_000

    col_main, col_ins = st.columns([2.25, 1.15], gap="large")

    with col_main:
        st.subheader("1. Ringkasan Kinerja (klik kartu untuk ubah Panel Insight)")
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            kartu_klik("Total Omzet", f"Rp {format_angka(total_omzet)}", "omzet_total", "btn_omzet_total", st.session_state["omzet_insight"])
        with k2:
            kartu_klik("Total Transaksi", f"{format_angka(total_transaksi)} pembelian", "omzet_transaksi", "btn_omzet_transaksi", st.session_state["omzet_insight"])
        with k3:
            kartu_klik("Rata-rata / Transaksi", f"Rp {format_angka(aov)}", "omzet_aov", "btn_omzet_aov", st.session_state["omzet_insight"])
        with k4:
            kartu_klik("Porsi QRIS", f"{pct_qris:.1f}%", "omzet_qris", "btn_omzet_qris", st.session_state["omzet_insight"])

        st.caption(f"Rata-rata omzet per hari aktif: **Rp {format_angka(avg_harian)}** ({hari_aktif} hari aktif)")

        st.subheader("2. Tren Bulanan")
        c_t1, c_t2 = st.columns(2)
        with c_t1:
            fig1 = px.line(bulanan, x="bulan", y="omzet_juta", markers=True, text="omzet_juta",
                           title="Total Omzet per Bulan (Juta Rp)")
            fig1.update_traces(line_color=C_PRIMARY, fill="tozeroy", fillcolor="rgba(224,99,25,0.18)",
                               texttemplate="%{text:.1f} jt", textposition="top center")
            fig1.update_layout(yaxis_title="Juta Rp", xaxis_title=None, yaxis_rangemode="tozero")
            st.plotly_chart(style_plotly(fig1), use_container_width=True)
        with c_t2:
            fig2 = px.bar(bulanan, x="bulan", y="avg_harian_juta", text="avg_harian_juta",
                          title="Rata-rata Omzet per Hari Aktif (Juta Rp)")
            fig2.update_traces(marker_color="#B84718", texttemplate="%{text:.2f} jt", textposition="outside")
            fig2.update_layout(yaxis_title="Juta Rp", xaxis_title=None, yaxis_rangemode="tozero")
            st.plotly_chart(style_plotly(fig2), use_container_width=True)

        st.button(
            "💡 Lihat Insight Tren Bulanan",
            key="btn_omzet_tren",
            use_container_width=True,
            type="primary" if st.session_state["omzet_insight"] == "omzet_tren" else "secondary",
            on_click=lambda: st.session_state.__setitem__("omzet_insight", "omzet_tren"),
        )

        st.subheader("3. Pola Hari Ramai & Pembayaran")
        c_p1, c_p2 = st.columns(2)
        with c_p1:
            fig3 = px.bar(per_hari, x="hari", y="omzet_juta", text="omzet_juta",
                          title="Omzet Berdasarkan Hari")
            fig3.update_traces(marker_color="#8C3412", texttemplate="%{text:.1f} jt", textposition="outside")
            fig3.update_layout(yaxis_title="Juta Rp", xaxis_title=None, yaxis_rangemode="tozero")
            st.plotly_chart(style_plotly(fig3), use_container_width=True)
        with c_p2:
            fig4 = px.line(bulanan, x="bulan", y="pct_qris", markers=True, text="pct_qris",
                           title="Porsi QRIS per Bulan (%)")
            fig4.update_traces(line_color="#D97A00", texttemplate="%{text:.1f}%", textposition="top center")
            fig4.update_layout(yaxis_title="% dari Omzet", xaxis_title=None, yaxis_range=[0, 100])
            st.plotly_chart(style_plotly(fig4), use_container_width=True)

        b_h1, b_h2 = st.columns(2)
        with b_h1:
            st.button(
                "💡 Insight Hari Paling Ramai",
                key="btn_omzet_hari",
                use_container_width=True,
                type="primary" if st.session_state["omzet_insight"] == "omzet_hari" else "secondary",
                on_click=lambda: st.session_state.__setitem__("omzet_insight", "omzet_hari"),
            )
        with b_h2:
            st.button(
                "💡 Insight Pergeseran QRIS",
                key="btn_omzet_qris_tren",
                use_container_width=True,
                type="primary" if st.session_state["omzet_insight"] == "omzet_qris_tren" else "secondary",
                on_click=lambda: st.session_state.__setitem__("omzet_insight", "omzet_qris_tren"),
            )

        st.subheader("4. Detail Omzet Harian")
        detail = df[["tanggal", "hari", "bulan", "jumlah_pembelian", "qris", "tunai", "total_omset_perhari"]].copy()
        detail["tanggal"] = detail["tanggal"].dt.strftime("%Y-%m-%d")
        detail.columns = ["Tanggal", "Hari", "Bulan", "Jumlah Pembelian", "QRIS (Rp)", "Tunai (Rp)", "Total Omzet (Rp)"]
        for col in ["QRIS (Rp)", "Tunai (Rp)", "Total Omzet (Rp)"]:
            detail[col] = detail[col].map(format_angka)
        st.dataframe(detail, hide_index=True, use_container_width=True)

    # PANEL INSIGHT KHUSUS KANAN (OMZET)
    with col_ins:
        pilihan = st.session_state["omzet_insight"]
        if pilihan == "omzet_total":
            panel_insight(
                "Total Omzet",
                f"Total omzet pada filter ini adalah <b>Rp {format_angka(total_omzet)}</b> "
                f"dari {hari_aktif} hari aktif (rata-rata Rp {format_angka(avg_harian)}/hari).",
                "Gunakan angka ini sebagai acuan target dan pantau konsistensi hari aktif.",
            )
        elif pilihan == "omzet_transaksi":
            panel_insight(
                "Jumlah Transaksi",
                f"Tercatat <b>{format_angka(total_transaksi)} pembelian</b>. "
                f"Rata-rata sekitar {(total_transaksi / hari_aktif if hari_aktif else 0):.1f} transaksi per hari aktif.",
                "Jika trafik ramai tapi transaksi sedikit, dorong paket menu/bundling.",
            )
        elif pilihan == "omzet_aov":
            panel_insight(
                "Average Order Value (AOV)",
                f"Rata-rata belanja per transaksi adalah <b>Rp {format_angka(aov)}</b>.",
                "Naikkan AOV lewat upselling minuman (es teh/kopi) atau tambahan tahu/tempe/kerupuk.",
            )
        elif pilihan == "omzet_qris":
            panel_insight(
                "Porsi Pembayaran QRIS",
                f"QRIS menyumbang <b>Rp {format_angka(total_qris)}</b> (<b>{pct_qris:.1f}%</b>), "
                f"sedangkan tunai Rp {format_angka(total_tunai)} ({100 - pct_qris:.1f}%).",
                "Tempel QRIS di kasir & meja agar pembayaran non-tunai meningkat.",
            )
        elif pilihan == "omzet_tren":
            if len(bulanan) > 0:
                top_b = bulanan.sort_values("avg_harian_juta", ascending=False).iloc[0]
                low_b = bulanan.sort_values("avg_harian_juta", ascending=True).iloc[0]
                panel_insight(
                    "Tren Bulanan",
                    f"Rata-rata harian tertinggi di <b>{top_b['bulan']}</b> "
                    f"(Rp {top_b['avg_harian_juta']:.2f} juta/hari aktif), terendah di <b>{low_b['bulan']}</b> "
                    f"(Rp {low_b['avg_harian_juta']:.2f} juta/hari aktif).",
                    "Jadikan bulan dengan rata-rata tertinggi sebagai patokan persiapan bahan baku.",
                )
            else:
                panel_insight("Tren Bulanan", "Data tidak tersedia.", "Ubah filter.")
        elif pilihan == "omzet_hari":
            if len(per_hari) > 0:
                top_h = per_hari.sort_values("omzet_juta", ascending=False).iloc[0]
                low_h = per_hari.sort_values("omzet_juta", ascending=True).iloc[0]
                panel_insight(
                    "Hari Paling Ramai",
                    f"Hari tersibuk: <b>{top_h['hari']}</b> (Rp {top_h['omzet_juta']:.1f} juta). "
                    f"Paling sepi: <b>{low_h['hari']}</b> (Rp {low_h['omzet_juta']:.1f} juta).",
                    "Tambahkan stok & shift di hari ramai; buat promo di hari sepi.",
                )
            else:
                panel_insight("Hari Paling Ramai", "Data hari kosong.", "Ubah filter.")
        elif pilihan == "omzet_qris_tren":
            if len(bulanan) > 0:
                q_awal = bulanan.iloc[0]["pct_qris"]
                q_akhir = bulanan.iloc[-1]["pct_qris"]
                panel_insight(
                    "Pergeseran QRIS",
                    f"Porsi QRIS bergerak dari <b>{q_awal:.1f}%</b> menjadi <b>{q_akhir:.1f}%</b> di akhir periode filter.",
                    "Pantau tren ini untuk melihat adopsi pembayaran non-tunai pelanggan.",
                )
            else:
                panel_insight("Pergeseran QRIS", "Data tidak tersedia.", "Ubah filter.")

# ==========================================
# TAB 2: BELANJA
# ==========================================
with tab2:
    st.markdown("""
    <div class="note-box">
        <b>Catatan Data:</b> Pengeluaran tersedia 11–30 April 2026 sesuai catatan sumber.
        Item Ayam/Ayam filet/Ayam paha digabung menjadi <b>Ayam</b>.
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    pilih_kategori = col1.selectbox(
        "Pilih Kategori",
        ["Semua"] + sorted(data_belanja["kategori"].dropna().unique().tolist()),
        key="f_kat_belanja",
    )
    pilih_hari = col2.selectbox(
        "Pilih Hari",
        ["Semua"] + [h for h in urutan_hari if h in data_belanja["hari"].unique()],
        key="f_hari_belanja",
    )

    dfb = data_belanja.copy()
    if pilih_kategori != "Semua":
        dfb = dfb[dfb["kategori"] == pilih_kategori]
    if pilih_hari != "Semua":
        dfb = dfb[dfb["hari"] == pilih_hari]

    total_belanja = dfb["nominal_pengeluaran"].sum()
    non_op = dfb[dfb["kategori"] == "Non-Operasional"]["nominal_pengeluaran"].sum()
    pct_non_op = (non_op / total_belanja * 100) if total_belanja > 0 else 0

    per_item = dfb.groupby("item_rapi", as_index=False).agg(
        total=("nominal_pengeluaran", "sum"),
        frekuensi=("nominal_pengeluaran", "count"),
    ).sort_values("total", ascending=False)

    top10 = per_item.head(10).copy()
    top10["juta"] = top10["total"] / 1_000_000

    per_kat = dfb.groupby("kategori", as_index=False)["nominal_pengeluaran"].sum()

    col_main, col_ins = st.columns([2.25, 1.15], gap="large")

    with col_main:
        st.subheader("1. Ringkasan Pengeluaran (klik kartu untuk ubah Panel Insight)")
        k1, k2, k3 = st.columns(3)
        with k1:
            kartu_klik("Total Pengeluaran", f"Rp {format_angka(total_belanja)}", "belanja_total", "btn_belanja_total", st.session_state["belanja_insight"])
        with k2:
            kartu_klik("Jumlah Baris Item", f"{len(dfb)} transaksi", "belanja_baris", "btn_belanja_baris", st.session_state["belanja_insight"])
        with k3:
            kartu_klik("Porsi Non-Operasional", f"{pct_non_op:.1f}%", "belanja_nonop", "btn_belanja_nonop", st.session_state["belanja_insight"])

        st.subheader("2. Top Item & Kategori")
        c_b1, c_b2 = st.columns(2)
        with c_b1:
            fig5 = px.bar(top10, x="juta", y="item_rapi", orientation="h", text="juta",
                          title="Top 10 Item Pengeluaran (Juta Rp)")
            fig5.update_traces(marker_color=C_PRIMARY, texttemplate="%{text:.2f} jt", textposition="outside")
            fig5.update_layout(xaxis_title="Juta Rp", yaxis_title=None, yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(style_plotly(fig5, height=380), use_container_width=True)
        with c_b2:
            fig6 = px.pie(per_kat, names="kategori", values="nominal_pengeluaran",
                          title="Proporsi Operasional vs Non-Operasional",
                          color="kategori",
                          color_discrete_sequence=[C_PRIMARY, C_GOLD])
            fig6.update_traces(textinfo="label+percent")
            st.plotly_chart(style_plotly(fig6, height=380), use_container_width=True)

        b1, b2, b3 = st.columns(3)
        with b1:
            st.button(
                "💡 Insight Top Item",
                key="btn_belanja_top",
                use_container_width=True,
                type="primary" if st.session_state["belanja_insight"] == "belanja_top" else "secondary",
                on_click=lambda: st.session_state.__setitem__("belanja_insight", "belanja_top"),
            )
        with b2:
            st.button(
                "💡 Insight Frekuensi Beli",
                key="btn_belanja_frek",
                use_container_width=True,
                type="primary" if st.session_state["belanja_insight"] == "belanja_frekuensi" else "secondary",
                on_click=lambda: st.session_state.__setitem__("belanja_insight", "belanja_frekuensi"),
            )
        with b3:
            st.button(
                "💡 Insight Non-Operasional",
                key="btn_belanja_nonop_detail",
                use_container_width=True,
                type="primary" if st.session_state["belanja_insight"] == "belanja_nonop_detail" else "secondary",
                on_click=lambda: st.session_state.__setitem__("belanja_insight", "belanja_nonop_detail"),
            )

        st.subheader("3. Rincian Non-Operasional")
        non_op_df = dfb[dfb["kategori"] == "Non-Operasional"][["tanggal", "item", "nominal_pengeluaran"]].copy()
        if len(non_op_df) > 0:
            non_op_df["tanggal"] = non_op_df["tanggal"].dt.strftime("%Y-%m-%d")
            non_op_df.columns = ["Tanggal", "Item Non-Operasional", "Nominal (Rp)"]
            non_op_df["Nominal (Rp)"] = non_op_df["Nominal (Rp)"].map(format_angka)
            st.dataframe(non_op_df, hide_index=True, use_container_width=True)
        else:
            st.info("Tidak ada pengeluaran non-operasional pada filter ini.")

        st.subheader("4. Detail Pengeluaran Harian")
        detailb = dfb[["tanggal", "hari", "bulan", "item", "kategori", "nominal_pengeluaran"]].copy()
        detailb["tanggal"] = detailb["tanggal"].dt.strftime("%Y-%m-%d")
        detailb.columns = ["Tanggal", "Hari", "Bulan", "Item", "Kategori", "Nominal (Rp)"]
        detailb["Nominal (Rp)"] = detailb["Nominal (Rp)"].map(format_angka)
        st.dataframe(detailb, hide_index=True, use_container_width=True)

    # PANEL INSIGHT KHUSUS KANAN (BELANJA)
    with col_ins:
        pilihan = st.session_state["belanja_insight"]
        if pilihan == "belanja_total":
            panel_insight(
                "Total Pengeluaran",
                f"Total pengeluaran pada filter ini adalah <b>Rp {format_angka(total_belanja)}</b> "
                f"dari {len(dfb)} baris transaksi belanja.",
                "Fokuskan efisiensi pada pos pengeluaran terbesar untuk menekan modal harian.",
            )
        elif pilihan == "belanja_baris":
            panel_insight(
                "Jumlah Baris Item",
                f"Tercatat <b>{len(dfb)} transaksi belanja</b> pada periode 11–30 April.",
                "Pencatatan harian yang konsisten memudahkan pengecekan selisih kas dan stok.",
            )
        elif pilihan == "belanja_nonop":
            panel_insight(
                "Porsi Non-Operasional",
                f"Pengeluaran non-operasional sebesar <b>Rp {format_angka(non_op)}</b> "
                f"atau <b>{pct_non_op:.1f}%</b> dari total belanja.",
                "Pisahkan kas dapur dan pribadi agar perhitungan margin tetap bersih.",
            )
        elif pilihan == "belanja_top":
            if len(per_item) > 0:
                item_top = per_item.iloc[0]
                panel_insight(
                    "Top Item Pengeluaran",
                    f"Pos terbesar adalah <b>{item_top['item_rapi']}</b> sebesar "
                    f"Rp {format_angka(item_top['total'])} ({item_top['frekuensi']} kali beli).",
                    "Coba pembelian grosir atau cari supplier alternatif untuk item ini.",
                )
            else:
                panel_insight("Top Item", "Data kosong.", "Ubah filter.")
        elif pilihan == "belanja_frekuensi":
            if len(per_item) > 0:
                item_sering = per_item.sort_values("frekuensi", ascending=False).iloc[0]
                panel_insight(
                    "Frekuensi Pembelian",
                    f"Item yang paling sering dibeli adalah <b>{item_sering['item_rapi']}</b> "
                    f"sebanyak <b>{item_sering['frekuensi']} kali</b>.",
                    "Stok item frekuensi tinggi sebaiknya selalu tersedia dan dijadwalkan rutin.",
                )
            else:
                panel_insight("Frekuensi Beli", "Data kosong.", "Ubah filter.")
        elif pilihan == "belanja_nonop_detail":
            panel_insight(
                "Detail Non-Operasional",
                f"Total non-operasional <b>Rp {format_angka(non_op)}</b> ({pct_non_op:.1f}%). "
                f"Rinciannya ada di tabel bagian 3.",
                "Batasi pengeluaran non-operasional harian agar arus kas tetap sehat.",
            )