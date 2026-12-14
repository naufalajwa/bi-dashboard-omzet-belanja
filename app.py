import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Dashboard BI Omzet & Belanja", layout="wide")
st.title("Dashboard BI Omzet & Pengeluaran")
st.caption("Analisis Kinerja Penjualan (Juli–Desember 2026) & Pengeluaran (April 2026)")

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

    # Kelompokkan item ayam & telur agar tidak pecah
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
        return str(item).strip()

    belanja["item_rapi"] = belanja["item"].apply(rapikan_item)
    return omzet, belanja

data_omzet, data_belanja = load_data()

def format_angka(angka):
    return f"{angka:,.0f}".replace(",", ".")

urutan_bulan = ["Juli", "Agustus", "September", "Oktober", "November", "Desember"]
urutan_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

tab1, tab2 = st.tabs(["📈 Analisis Omzet", "🛒 Analisis Belanja"])

# ================= TAB OMZET =================
with tab1:
    st.info("Catatan: Data Desember 2026 baru tersedia sampai tanggal 7. Perbandingan bulanan disajikan bersama rata-rata per hari aktif agar adil.")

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

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Omzet", f"Rp {format_angka(total_omzet)}", border=True)
    c2.metric("Jumlah Transaksi", f"{format_angka(total_transaksi)} transaksi", border=True)
    c3.metric("Rata-rata / Transaksi (AOV)", f"Rp {format_angka(aov)}", border=True)
    c4.metric("% Pembayaran QRIS", f"{pct_qris:.1f}%", border=True)

    st.caption(f"Rata-rata omzet per hari aktif: **Rp {format_angka(avg_harian)}** ({hari_aktif} hari aktif)")

    # Agregasi bulanan (kronologis)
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

    # Omzet per hari dalam seminggu
    per_hari = df.groupby("hari", as_index=False)["total_omset_perhari"].sum()
    per_hari["hari"] = pd.Categorical(per_hari["hari"], categories=urutan_hari, ordered=True)
    per_hari = per_hari.sort_values("hari")
    per_hari["omzet_juta"] = per_hari["total_omset_perhari"] / 1_000_000

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Tren Omzet Bulanan (Kronologis)")
        fig1 = px.line(bulanan, x="bulan", y="omzet_juta", markers=True, text="omzet_juta")
        fig1.update_traces(line_color="#4389cc", fill="tozeroy", fillcolor="rgba(67,137,204,0.12)",
                           texttemplate="%{text:.1f} jt", textposition="top center")
        fig1.update_layout(height=340, xaxis_title=None, yaxis_title="Juta Rupiah", yaxis_rangemode="tozero")
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("Rata-rata Omzet per Hari Aktif")
        fig2 = px.bar(bulanan, x="bulan", y="avg_harian_juta", text="avg_harian_juta")
        fig2.update_traces(marker_color="#4389cc", texttemplate="%{text:.1f} jt", textposition="outside")
        fig2.update_layout(height=340, xaxis_title=None, yaxis_title="Juta Rupiah", yaxis_rangemode="tozero")
        st.plotly_chart(fig2, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Omzet Berdasarkan Hari dalam Seminggu")
        fig3 = px.bar(per_hari, x="hari", y="omzet_juta", text="omzet_juta")
        fig3.update_traces(marker_color="#2b7bba", texttemplate="%{text:.1f} jt", textposition="outside")
        fig3.update_layout(height=340, xaxis_title=None, yaxis_title="Juta Rupiah", yaxis_rangemode="tozero")
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        st.subheader("Pergeseran Pembayaran QRIS per Bulan")
        fig4 = px.line(bulanan, x="bulan", y="pct_qris", markers=True, text="pct_qris")
        fig4.update_traces(line_color="#f28e2b", texttemplate="%{text:.1f}%", textposition="top center")
        fig4.update_layout(height=340, xaxis_title=None, yaxis_title="% dari Omzet", yaxis_range=[0, 100])
        st.plotly_chart(fig4, use_container_width=True)

    # Insight otomatis
    if len(bulanan) > 0:
        bulan_top = bulanan.sort_values("avg_harian_juta", ascending=False).iloc[0]
        hari_top = per_hari.sort_values("omzet_juta", ascending=False).iloc[0]
        st.success(
            f"**Insight:** Rata-rata omzet harian tertinggi ada di bulan **{bulan_top['bulan']}** "
            f"(Rp {bulan_top['avg_harian_juta']:.1f} juta/hari aktif). "
            f"Hari paling ramai adalah **{hari_top['hari']}** (total Rp {hari_top['omzet_juta']:.1f} juta). "
            f"Secara keseluruhan, porsi QRIS baru **{pct_qris:.1f}%**—masih didominasi tunai."
        )

    st.subheader("Detail Omzet Harian")
    detail = df[["tanggal", "hari", "bulan", "jumlah_pembelian", "qris", "tunai", "total_omset_perhari"]].copy()
    detail["tanggal"] = detail["tanggal"].dt.strftime("%Y-%m-%d")
    detail.columns = ["Tanggal", "Hari", "Bulan", "Jumlah Pembelian", "QRIS (Rp)", "Tunai (Rp)", "Total Omzet (Rp)"]
    for col in ["QRIS (Rp)", "Tunai (Rp)", "Total Omzet (Rp)"]:
        detail[col] = detail[col].map(format_angka)
    st.dataframe(detail, hide_index=True, use_container_width=True)

# ================= TAB BELANJA =================
with tab2:
    st.info("Catatan: Data belanja hanya tersedia 11–30 April 2026 sesuai catatan sumber. Item Ayam/Ayam filet/Ayam paha sudah digabung menjadi 'Ayam'.")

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

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Pengeluaran", f"Rp {format_angka(total_belanja)}", border=True)
    c2.metric("Jumlah Baris Item", f"{len(dfb)} baris", border=True)
    c3.metric("Porsi Non-Operasional", f"{pct_non_op:.1f}%", border=True)

    per_item = dfb.groupby("item_rapi", as_index=False).agg(
        total=("nominal_pengeluaran", "sum"),
        frekuensi=("nominal_pengeluaran", "count")
    ).sort_values("total", ascending=False)
    top10 = per_item.head(10).copy()
    top10["juta"] = top10["total"] / 1_000_000

    per_kat = dfb.groupby("kategori", as_index=False)["nominal_pengeluaran"].sum()
    per_kat["juta"] = per_kat["nominal_pengeluaran"] / 1_000_000

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top 10 Item Pengeluaran Terbesar")
        fig5 = px.bar(top10, x="juta", y="item_rapi", orientation="h", text="juta")
        fig5.update_traces(marker_color="#4389cc", texttemplate="%{text:.2f} jt", textposition="outside")
        fig5.update_layout(height=380, xaxis_title="Juta Rupiah", yaxis_title=None,
                           yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        st.subheader("Proporsi Operasional vs Non-Operasional")
        fig6 = px.pie(per_kat, names="kategori", values="nominal_pengeluaran",
                      color="kategori",
                      color_discrete_sequence=["#4389cc", "#e15759"])
        fig6.update_layout(height=380)
        st.plotly_chart(fig6, use_container_width=True)

    # Detail item non-operasional
    non_op_df = dfb[dfb["kategori"] == "Non-Operasional"][["tanggal", "item", "nominal_pengeluaran"]].copy()
    if len(non_op_df) > 0:
        non_op_df["tanggal"] = non_op_df["tanggal"].dt.strftime("%Y-%m-%d")
        non_op_df.columns = ["Tanggal", "Item Non-Operasional", "Nominal (Rp)"]
        non_op_df["Nominal (Rp)"] = non_op_df["Nominal (Rp)"].map(format_angka)
        st.warning("Rincian pengeluaran non-operasional:")
        st.dataframe(non_op_df, hide_index=True, use_container_width=True)

    # Insight belanja
    if len(per_item) > 0:
        item_top = per_item.iloc[0]
        item_sering = per_item.sort_values("frekuensi", ascending=False).iloc[0]
        st.success(
            f"**Insight:** Pengeluaran terbesar berasal dari **{item_top['item_rapi']}** "
            f"(Rp {item_top['total']:,.0f}). "
            f"Item yang paling sering dibeli adalah **{item_sering['item_rapi']}** "
            f"({item_sering['frekuensi']} kali). "
            f"Pengeluaran non-operasional hanya **{pct_non_op:.1f}%**, sisanya operasional."
        )

    st.subheader("Detail Pengeluaran")
    detailb = dfb[["tanggal", "hari", "bulan", "item", "kategori", "nominal_pengeluaran"]].copy()
    detailb["tanggal"] = detailb["tanggal"].dt.strftime("%Y-%m-%d")
    detailb.columns = ["Tanggal", "Hari", "Bulan", "Item", "Kategori", "Nominal (Rp)"]
    detailb["Nominal (Rp)"] = detailb["Nominal (Rp)"].map(format_angka)
    st.dataframe(detailb, hide_index=True, use_container_width=True)