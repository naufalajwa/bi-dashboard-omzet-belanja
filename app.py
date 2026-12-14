# Import Library
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Pengaturan Halaman
st.set_page_config(page_title="Dashboard Bisnis", layout="wide")
st.title("Dashboard Omzet & Pengeluaran")
st.caption("Business Intelligence | Omzet Juli–Desember 2026 & Belanja April 2026")

# Membaca data excel (1 file, banyak sheet)
file = Path(__file__).parent / "Data_Warehouse.xlsx"

@st.cache_data
def load_data():
    dim_waktu = pd.read_excel(file, sheet_name="Dim_Date")
    fakta_omzet = pd.read_excel(file, sheet_name="Fact_Omzet")
    fakta_belanja = pd.read_excel(file, sheet_name="Fact_Belanja")

    # Rapikan nama kolom omzet & tanggal
    fakta_omzet.columns = [c.strip().replace(" ", "_").replace("__", "_") for c in fakta_omzet.columns]
    if "total_omset_perhari" in fakta_omzet.columns:
        pass
    elif "total_omset__perhari" in fakta_omzet.columns:
        fakta_omzet = fakta_omzet.rename(columns={"total_omset__perhari": "total_omset_perhari"})
    else:
        for c in fakta_omzet.columns:
            if "total_omset" in c:
                fakta_omzet = fakta_omzet.rename(columns={c: "total_omset_perhari"})

    # Pastikan tipe tanggal
    dim_waktu["Tanggal"] = pd.to_datetime(dim_waktu["Tanggal"])
    fakta_omzet["tanggal"] = pd.to_datetime(fakta_omzet["tanggal"])
    fakta_belanja["Tanggal"] = pd.to_datetime(fakta_belanja["Tanggal"])

    # Merge fakta ke dimensi waktu
    omzet = fakta_omzet.merge(
        dim_waktu, left_on="tanggal", right_on="Tanggal",
        how="left", validate="many_to_one"
    )
    belanja = fakta_belanja.merge(
        dim_waktu, on="Tanggal",
        how="left", validate="many_to_one"
    )
    return omzet, belanja

data_omzet, data_belanja = load_data()

# Fungsi format angka Indonesia
def format_angka(angka):
    return f"{angka:,.0f}".replace(",", ".")

# Membuat Tab
tab1, tab2 = st.tabs(["Omzet (Juli-Desember)", "Belanja (April)"])

# ==========================================
# TAB 1: OMZET
# ==========================================
with tab1:
    # Filter
    col1, col2 = st.columns(2)
    pilih_bulan = col1.selectbox(
        "Pilih Bulan", ["Semua"] + sorted(data_omzet["Bulan"].dropna().unique().tolist())
    )
    pilih_hari = col2.selectbox(
        "Pilih Hari", ["Semua"] + sorted(data_omzet["Hari"].dropna().unique().tolist())
    )
    df = data_omzet.copy()
    if pilih_bulan != "Semua":
        df = df[df["Bulan"] == pilih_bulan]
    if pilih_hari != "Semua":
        df = df[df["Hari"] == pilih_hari]

    # KPI / Scorecard
    total_omzet = df["total_omset_perhari"].sum()
    total_transaksi = df["jumlah_pembelian"].sum()
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Omzet", "Rp" + format_angka(total_omzet), border=True)
    col2.metric("Jumlah Pembelian", format_angka(total_transaksi) + " transaksi", border=True)
    col3.metric("Total QRIS", "Rp" + format_angka(df["QRIS"].sum()), border=True)

    # Agregasi Omzet Bulanan
    bulanan = df.groupby("Bulan", as_index=False)["total_omset_perhari"].sum()
    bulanan["Omzet (Juta)"] = bulanan["total_omset_perhari"] / 1000000

    # Agregasi QRIS vs Tunai
    total_qris = df["QRIS"].sum()
    total_tunai = df["TUNAI"].sum()

    # Grafik
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Tren Omzet Bulanan")
        st.caption("Dalam juta rupiah")
        fig1 = px.line(bulanan, x="Bulan", y="Omzet (Juta)", markers=True, text="Omzet (Juta)")
        fig1.update_traces(
            line_color="#4389cc", fill="tozeroy", fillcolor="rgba(67,137,204,0.12)",
            texttemplate="%{text:.1f}", textposition="top center", cliponaxis=False
        )
        fig1.update_layout(
            height=350, xaxis_title=None, yaxis_title=None,
            margin=dict(l=10, r=15, t=30, b=15), yaxis_rangemode="tozero"
        )
        st.plotly_chart(fig1, width="stretch")

    with col2:
        st.subheader("Metode Pembayaran")
        st.caption("QRIS vs Tunai")
        fig2 = px.pie(
            names=["QRIS", "Tunai"], values=[total_qris, total_tunai],
            color_discrete_sequence=["#4389cc", "#a3c9e2"]
        )
        fig2.update_layout(height=350, margin=dict(l=10, r=15, t=30, b=15))
        st.plotly_chart(fig2, width="stretch")

    # Tabel Detail
    st.subheader("Detail Omzet Harian")
    detail = df[["tanggal", "Hari", "Bulan", "jumlah_pembelian", "QRIS", "TUNAI", "total_omset_perhari"]].copy()
    detail.columns = ["Tanggal", "Hari", "Bulan", "Jumlah Pembelian", "QRIS (Rp)", "Tunai (Rp)", "Total Omzet (Rp)"]
    detail["QRIS (Rp)"] = detail["QRIS (Rp)"].map(format_angka)
    detail["Tunai (Rp)"] = detail["Tunai (Rp)"].map(format_angka)
    detail["Total Omzet (Rp)"] = detail["Total Omzet (Rp)"].map(format_angka)
    st.dataframe(detail, hide_index=True, width="stretch")

# ==========================================
# TAB 2: BELANJA
# ==========================================
with tab2:
    # Filter
    col1, col2 = st.columns(2)
    pilih_kategori = col1.selectbox(
        "Pilih Kategori", ["Semua"] + sorted(data_belanja["Kategori"].dropna().unique().tolist())
    )
    pilih_hari = col2.selectbox(
        "Pilih Hari", ["Semua"] + sorted(data_belanja["Hari"].dropna().unique().tolist())
    )
    dfb = data_belanja.copy()
    if pilih_kategori != "Semua":
        dfb = dfb[dfb["Kategori"] == pilih_kategori]
    if pilih_hari != "Semua":
        dfb = dfb[dfb["Hari"] == pilih_hari]

    # KPI
    total_belanja = dfb["Nominal_Pengeluaran"].sum()
    col1, col2 = st.columns(2)
    col1.metric("Total Pengeluaran", "Rp" + format_angka(total_belanja), border=True)
    col2.metric("Jumlah Item Tercatat", format_angka(len(dfb)) + " baris", border=True)

    # Agregasi per Item
    per_item = dfb.groupby("Item", as_index=False)["Nominal_Pengeluaran"].sum()
    per_item["Pengeluaran (Juta)"] = per_item["Nominal_Pengeluaran"] / 1000000
    per_item = per_item.sort_values("Nominal_Pengeluaran", ascending=False).head(10)

    # Agregasi per Kategori
    per_kategori = dfb.groupby("Kategori", as_index=False)["Nominal_Pengeluaran"].sum()
    per_kategori["Pengeluaran (Juta)"] = per_kategori["Nominal_Pengeluaran"] / 1000000

    # Grafik
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top 10 Item Termahal")
        st.caption("Dalam juta rupiah")
        fig3 = px.bar(per_item, x="Item", y="Pengeluaran (Juta)", text="Pengeluaran (Juta)")
        fig3.update_traces(
            marker_color="#4389cc", texttemplate="%{text:.1f}",
            textposition="outside", cliponaxis=False
        )
        fig3.update_layout(
            height=350, xaxis_title=None, yaxis_title=None,
            margin=dict(l=10, r=15, t=30, b=15), yaxis_rangemode="tozero"
        )
        st.plotly_chart(fig3, width="stretch")

    with col2:
        st.subheader("Proporsi Kategori")
        st.caption("Operasional vs Non-Operasional")
        fig4 = px.bar(per_kategori, x="Kategori", y="Pengeluaran (Juta)", text="Pengeluaran (Juta)")
        fig4.update_traces(
            marker_color="#4389cc", texttemplate="%{text:.1f}",
            textposition="outside", cliponaxis=False
        )
        fig4.update_layout(
            height=350, xaxis_title=None, yaxis_title=None,
            margin=dict(l=10, r=15, t=30, b=15), yaxis_rangemode="tozero"
        )
        st.plotly_chart(fig4, width="stretch")

    # Tabel Detail
    st.subheader("Detail Pengeluaran")
    detailb = dfb[["Tanggal", "Hari", "Bulan", "Item", "Kategori", "Nominal_Pengeluaran"]].copy()
    detailb.columns = ["Tanggal", "Hari", "Bulan", "Item", "Kategori", "Nominal (Rp)"]
    detailb["Nominal (Rp)"] = detailb["Nominal (Rp)"].map(format_angka)
    st.dataframe(detailb, hide_index=True, width="stretch")