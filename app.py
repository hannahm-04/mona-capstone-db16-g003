import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# =========================
# 1. Konfigurasi Halaman
# =========================
st.set_page_config(
    page_title="MONA - Personal Finance Dashboard",
    page_icon="💸",
    layout="wide",
)

sns.set_theme(style="whitegrid")
PASTEL_PALETTE = {
    "Income": "#6BAED6",
    "Expense": "#F28B82",
    "Needs": "#74C0FC",
    "Wants": "#F783AC",
    "Savings": "#63E6BE",
    "Target": "#CED4DA",
}


# =========================
# 2. Load & Cleaning Data
# =========================
@st.cache_data
def load_and_clean_data():
    url = (
        "https://raw.githubusercontent.com/hannahm-04/mona-capstone-db16-g003/"
        "main/budgetwise_finance_dataset.csv"
    )
    df = pd.read_csv(url)

    # 1. Hapus duplikat penuh & kolom tidak relevan
    df.drop_duplicates(inplace=True)
    df.drop(columns=["transaction_id", "user_id", "notes"], inplace=True, errors="ignore")

    # 2. Standardisasi teks & perbaikan typo
    df["transaction_type"] = df["transaction_type"].astype(str).str.strip().str.title()

    category_map = {
        "food": "Food", "foods": "Food", "fod": "Food", "foodd": "Food",
        "rent": "Rent", "rentt": "Rent", "rnt": "Rent",
        "travel": "Travel", "traval": "Travel", "travl": "Travel",
        "entertainment": "Entertainment", "entertain": "Entertainment", "entrtnmnt": "Entertainment",
        "utilities": "Utilities", "utility": "Utilities", "utilties": "Utilities", "utlities": "Utilities",
        "education": "Education", "educaton": "Education", "edu": "Education",
        "health": "Health", "helth": "Health",
        "savings": "Savings", "saving": "Savings",
        "others": "Others", "other": "Others", "misc": "Others",
        "salary": "Salary", "bonus": "Bonus", "freelance": "Freelance", "investment": "Investment",
    }
    df["category"] = df["category"].astype(str).str.strip().str.lower().map(category_map)

    payment_map = {
        "upi": "UPI",
        "card": "Card", "crd": "Card",
        "cash": "Cash", "csh": "Cash",
        "bank transfer": "Bank Transfer", "bank transfr": "Bank Transfer",
        "banktransfer": "Bank Transfer", "bank_transfer": "Bank Transfer",
    }
    df["payment_mode"] = df["payment_mode"].astype(str).str.strip().str.lower().map(payment_map)

    location_map = {
        "ahm": "Ahmedabad", "ahmedabad": "Ahmedabad",
        "ban": "Bangalore", "bangalore": "Bangalore",
        "che": "Chennai", "chennai": "Chennai",
        "del": "Delhi", "delhi": "Delhi",
        "hyd": "Hyderabad", "hyderabad": "Hyderabad",
        "jai": "Jaipur", "jaipur": "Jaipur",
        "kol": "Kolkata", "kolkata": "Kolkata",
        "luc": "Lucknow", "lucknow": "Lucknow",
        "mum": "Mumbai", "mumbai": "Mumbai",
        "pun": "Pune", "pune": "Pune",
    }
    df["location"] = df["location"].astype(str).str.strip().str.lower().map(location_map)

    # 3. Parsing tanggal campuran
    def parse_mixed_date(s):
        if pd.isna(s):
            return pd.NaT
        s = str(s).strip()
        for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d-%m-%y", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return pd.to_datetime(s, format=fmt)
            except ValueError:
                continue
        return pd.to_datetime(s, errors="coerce")

    df["date"] = df["date"].apply(parse_mixed_date)

    # 4. Bersihkan nominal
    df["amount"] = pd.to_numeric(
        df["amount"]
        .astype(str)
        .str.replace(r"(?i)rs\.?", "", regex=True)
        .str.replace(r"[^\d.-]", "", regex=True),
        errors="coerce",
    )

    # 5. Tangani missing values
    df.dropna(subset=["date", "amount"], inplace=True)
    df["category"] = df["category"].fillna("Others")
    df["payment_mode"] = df["payment_mode"].fillna("Unknown")
    df["location"] = df["location"].fillna("Unknown")

    # 6. Tangani inaccurate values & outlier dummy
    df["amount"] = df["amount"].abs()
    df = df[df["amount"] > 0].copy()
    df = df[~df["amount"].isin([999_999, 999_999_999])].copy()

    # 7. Feature engineering
    expense_budget_map = {
        "Food": "Needs", "Rent": "Needs", "Utilities": "Needs",
        "Health": "Needs", "Education": "Needs",
        "Travel": "Wants", "Entertainment": "Wants", "Others": "Wants",
        "Savings": "Savings",
    }
    df["budget_group"] = np.where(
        df["transaction_type"] == "Income",
        "Income",
        df["category"].map(expense_budget_map),
    )
    df["year_month"] = df["date"].dt.to_period("M").astype(str)
    df["day_name"] = df["date"].dt.day_name()
    df["is_weekend"] = df["date"].dt.dayofweek >= 5
    df["is_payday_period"] = (df["date"].dt.day <= 5) | (df["date"].dt.day >= 25)

    return df.sort_values("date").reset_index(drop=True)


# =========================
# Helper: Korelasi Masalah Bisnis
# =========================
def build_business_insights(
    expense_df, total_income, total_expense, saving_rate, cut_pct=15, target_saving_rate=20.0
):
    if expense_df.empty or total_income <= 0:
        return {
            "top_category": "-",
            "top_group": "-",
            "headline": "Data belum cukup untuk menyimpulkan kategori pengeluaran tertinggi.",
            "items": [],
        }

    cat_summary = (
        expense_df.groupby(["category", "budget_group"])["amount"]
        .agg(total="sum", count="count", mean="mean")
        .sort_values("total", ascending=False)
    )
    top_cat, top_group = cat_summary.index[0]
    top_row = cat_summary.iloc[0]
    top_share_exp = (top_row["total"] / total_expense * 100) if total_expense > 0 else 0.0
    top_share_inc = (top_row["total"] / total_income * 100)

    saved_est = top_row["total"] * (cut_pct / 100.0)
    proj_saving_rate = ((total_income - (total_expense - saved_est)) / total_income) * 100

    if top_group == "Wants":
        budget_interp = (
            "Dominasi di pos **Wants** mengindikasikan tekanan anggaran lebih banyak dipicu "
            "kebutuhan diskresioner/gaya hidup, sehingga paling realistis dijadikan tuas penghematan awal."
        )
        budget_level = "warning"
    elif top_group == "Needs":
        budget_interp = (
            "Dominasi di pos **Needs** menunjukkan pengeluaran terbesar bersifat struktural/wajib. "
            "Pemangkasan agresif berisiko tidak berkelanjutan; lebih tepat dioptimalkan lewat efisiensi biaya."
        )
        budget_level = "info"
    else:
        budget_interp = (
            "Kategori tertinggi berada di pos **Savings**, yang mencerminkan alokasi akumulasi aset "
            "selama periode terpilih."
        )
        budget_level = "success"

items = [
        {
            "level": budget_level,
            "problem": "Pos Pengeluaran Paling Menguras Dompet",
            "answer": (
                f"Uang paling banyak habis untuk **{top_cat}** (sekitar **{top_share_exp:.1f}%** dari total "
                f"pengeluaran, total **{top_row['total']:,.0f}**). Karena ini termasuk kebutuhan utama "
                f"({top_group}), susah kalau langsung dipotong habis—lebih masuk akal dicari cara "
                f"menekannya pelan-pelan, misalnya negosiasi harga atau berbagi biaya."
            ),
        },
        {
            "level": "info",
            "problem": "Kebiasaan Jajan & 'Bocor Halus'",
            "answer": (
                f"Yang paling sering bikin tangan gatal transaksi adalah **{freq_cat}**, sementara "
                f"**{top_cat}** muncul {int(top_row['count'])} kali (rata-rata {top_row['mean']:,.0f} per "
                f"transaksi).{time_note} Intinya, ngatur uang itu bukan cuma ngecek tagihan gede, tapi juga "
                f"ngasih batas belanja harian/mingguan."
            ),
        },
        {
            "level": (
                "error" if (target_saving_rate - saving_rate) > 0 else "success"
            ),
            "problem": "Sisa Uang Buat Ditabung",
            "answer": (
                f"Dari pemasukan, sisa yang bisa ditabung sekarang **{saving_rate:.2f}%** "
                f"(target idealnya minimal {target_saving_rate:.0f}%). "
                + (
                    f"Kalau belanja **{top_cat}** bisa ditekan **{cut_pct}%** (~{saved_est:,.0f}), "
                    f"perkiraan porsi tabungan bisa naik ke **{proj_saving_rate:.2f}%**."
                    if (target_saving_rate - saving_rate) > 0
                    else f"Ini sudah aman di atas target; kuncinya jaga **{top_cat}** biar gak ikut melonjak di bulan depan."
                ),
            ),
        },
    ]

    freq_cat = expense_df["category"].value_counts().index[0]
    weekend_mean = expense_df.loc[expense_df["is_weekend"], "amount"].mean()
    weekday_mean = expense_df.loc[~expense_df["is_weekend"], "amount"].mean()
    time_note = ""
    if pd.notna(weekend_mean) and pd.notna(weekday_mean) and weekday_mean > 0:
        diff_pct = ((weekend_mean - weekday_mean) / weekday_mean) * 100
        time_note = (
            f" Rata-rata transaksi *weekend* ({weekend_mean:,.0f}) tercatat {diff_pct:+.1f}% "
            f"dibanding *weekday* ({weekday_mean:,.0f})."
        )

    items.append(
        {
            "level": "info",
            "problem": "Deteksi 'Bocor Halus' & Pola Transaksi",
            "answer": (
                f"Frekuensi transaksi terbanyak ada pada **{freq_cat}**, sedangkan **{top_cat}** mencatat "
                f"{int(top_row['count'])} transaksi (rata-rata {top_row['mean']:,.0f}/transaksi).{time_note} "
                "Artinya, kontrol anggaran tidak cukup hanya memantau nominal besar sesekali, "
                "tetapi juga batas per periode."
            ),
        }
    )

    gap_pct = target_saving_rate - saving_rate
    if gap_pct > 0:
        items.append(
            {
                "level": "error",
                "problem": f"Gap Saving Rate terhadap Target {target_saving_rate:.0f}%",
                "answer": (
                    f"Saving Rate aktual **{saving_rate:.2f}%** (kurang **{gap_pct:.2f} poin** dari target). "
                    f"Simulasi menekan **{top_cat}** sebesar **{cut_pct}%** (~{saved_est:,.0f}) menggeser "
                    f"proyeksi Saving Rate ke **{proj_saving_rate:.2f}%**."
                ),
            }
        )
    else:
        items.append(
            {
                "level": "success",
                "problem": f"Pencapaian Target Saving Rate {target_saving_rate:.0f}%",
                "answer": (
                    f"Saving Rate aktual **{saving_rate:.2f}%** sudah memenuhi target; fokuskan evaluasi pada "
                    f"menjaga **{top_cat}** agar tidak melebar saat terjadi lonjakan di periode berikutnya."
                ),
            }
        )

    return {
        "top_category": top_cat,
        "top_group": top_group,
        "headline": f"Pengeluaran tertinggi: {top_cat} ({top_share_exp:.1f}% dari total pengeluaran)",
        "items": items,
    }


df = load_and_clean_data()

# =========================
# 3. Sidebar Filter
# =========================
st.sidebar.title("Filter Dashboard")
st.sidebar.markdown("**MONA** — Tim `DB16-G003`")

min_date = df["date"].min().date()
max_date = df["date"].max().date()

date_range = st.sidebar.date_input(
    "Rentang Tanggal",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

all_payments = sorted(df["payment_mode"].unique().tolist())
selected_payments = st.sidebar.multiselect(
    "Metode Pembayaran",
    options=all_payments,
    default=all_payments,
)

all_locations = sorted(df["location"].unique().tolist())
selected_locations = st.sidebar.multiselect(
    "Lokasi",
    options=all_locations,
    default=all_locations,
)

filtered_df = df[
    (df["date"].dt.date >= start_date)
    & (df["date"].dt.date <= end_date)
    & (df["payment_mode"].isin(selected_payments))
    & (df["location"].isin(selected_locations))
].copy()

expense_df = filtered_df[filtered_df["transaction_type"] == "Expense"].copy()

# =========================
# 4. Header & KPI Utama
# =========================
st.title("💸 MONA: Money Organizer & Navigation Assistant")
st.caption("Dashboard Analisis Keuangan Personal (BudgetWise Dataset 2021–2024) | Tim DB16-G003")

total_income = filtered_df.loc[filtered_df["transaction_type"] == "Income", "amount"].sum()
total_expense = expense_df["amount"].sum()
net_cashflow = total_income - total_expense
saving_rate = (net_cashflow / total_income * 100) if total_income > 0 else 0.0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Pemasukan", f"{total_income:,.0f}")
col2.metric("Total Pengeluaran", f"{total_expense:,.0f}")
col3.metric("Net Cashflow", f"{net_cashflow:,.0f}")
col4.metric("Saving Rate", f"{saving_rate:.2f}%")

st.divider()

if filtered_df.empty:
    st.warning("Tidak ada data yang cocok dengan filter yang dipilih.")
    st.stop()

# =========================
# 5. Evaluasi Aturan 50/30/20
# =========================
st.subheader("1. Evaluasi Aturan Anggaran 50/30/20")

budget_totals = (
    expense_df.groupby("budget_group")["amount"]
    .sum()
    .reindex(["Needs", "Wants", "Savings"], fill_value=0)
)
budget_ratio = (budget_totals / total_income * 100) if total_income > 0 else budget_totals * 0
target_ratio = pd.Series({"Needs": 50, "Wants": 30, "Savings": 20})

comparison = pd.DataFrame({
    "Nominal Aktual": budget_totals,
    "Aktual (%)": budget_ratio,
    "Target (%)": target_ratio,
    "Selisih (poin %)": budget_ratio - target_ratio,
})

c1, c2 = st.columns([1.2, 1])
with c1:
    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(comparison.index))
    width = 0.35
    ax.bar(x - width / 2, comparison["Aktual (%)"], width, label="Aktual (%)", color="#74C0FC")
    ax.bar(x + width / 2, comparison["Target (%)"], width, label="Target 50/30/20 (%)", color="#CED4DA")
    ax.set_xticks(x)
    ax.set_xticklabels(comparison.index)
    ax.set_ylabel("Persentase dari Income (%)")
    ax.set_title("Proporsi Aktual vs Target 50/30/20")
    ax.legend()
    plt.tight_layout()
    st.pyplot(fig)

with c2:
    st.dataframe(
        comparison.style.format({
            "Nominal Aktual": "{:,.0f}",
            "Aktual (%)": "{:.2f}%",
            "Target (%)": "{:.0f}%",
            "Selisih (poin %)": "{:+.2f}%",
        }),
        width="stretch",
    )
    st.info(
        "Catatan: Pos **Savings** pada tabel merupakan alokasi yang tercatat sebagai kategori transaksi. "
        "Sedangkan **Saving Rate** di atas dihitung dari `(Income - Expense) / Income`."
    )

st.divider()

# =========================
# 6. Deteksi "Bocor Halus" & Pola Waktu
# =========================
st.subheader("2. Deteksi 'Bocor Halus' & Pola Waktu Pengeluaran")

tab1, tab2, tab3 = st.tabs(["Kategori Pengeluaran", "Metode Pembayaran", "Weekend & Payday"])

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        cat_order = expense_df["category"].value_counts().index
        sns.countplot(data=expense_df, y="category", order=cat_order, color="#74C0FC", ax=ax)
        ax.set_title("Frekuensi Transaksi per Kategori")
        ax.set_xlabel("Jumlah Transaksi")
        ax.set_ylabel("Kategori")
        plt.tight_layout()
        st.pyplot(fig)

    with col_b:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        sns.histplot(expense_df["amount"], bins=40, kde=True, color="#F28B82", ax=ax)
        ax.set_title("Distribusi Nominal Pengeluaran")
        ax.set_xlabel("Nominal")
        ax.set_ylabel("Frekuensi")
        plt.tight_layout()
        st.pyplot(fig)

with tab2:
    col_a, col_b = st.columns(2)
    with col_a:
        pay_count = expense_df["payment_mode"].value_counts().reset_index()
        pay_count.columns = ["payment_mode", "count"]
        fig, ax = plt.subplots(figsize=(6.5, 4))
        sns.barplot(data=pay_count, x="payment_mode", y="count", color="#B197FC", ax=ax)
        ax.set_title("Frekuensi Pengeluaran per Metode Pembayaran")
        ax.set_xlabel("Metode Pembayaran")
        ax.set_ylabel("Jumlah Transaksi")
        plt.tight_layout()
        st.pyplot(fig)

    with col_b:
        pay_avg = (
            expense_df.groupby("payment_mode")["amount"]
            .mean()
            .sort_values(ascending=False)
            .reset_index()
        )
        fig, ax = plt.subplots(figsize=(6.5, 4))
        sns.barplot(data=pay_avg, x="payment_mode", y="amount", color="#63E6BE", ax=ax)
        ax.set_title("Rata-rata Nominal per Metode Pembayaran")
        ax.set_xlabel("Metode Pembayaran")
        ax.set_ylabel("Rata-rata Nominal")
        plt.tight_layout()
        st.pyplot(fig)

with tab3:
    col_a, col_b = st.columns(2)
    with col_a:
        weekend_avg = expense_df.groupby("is_weekend")["amount"].mean().reset_index()
        weekend_avg["Label"] = weekend_avg["is_weekend"].map({False: "Weekday", True: "Weekend"})
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(
            data=weekend_avg,
            x="Label",
            y="amount",
            hue="Label",
            palette=["#74C0FC", "#F783AC"],
            legend=False,
            ax=ax,
        )
        ax.set_title("Rata-rata Pengeluaran: Weekday vs Weekend")
        ax.set_xlabel("")
        ax.set_ylabel("Rata-rata Nominal")
        plt.tight_layout()
        st.pyplot(fig)

    with col_b:
        payday_avg = expense_df.groupby("is_payday_period")["amount"].mean().reset_index()
        payday_avg["Label"] = payday_avg["is_payday_period"].map(
            {False: "Non-Payday", True: "Payday (Tgl 25–5)"}
        )
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(
            data=payday_avg,
            x="Label",
            y="amount",
            hue="Label",
            palette=["#CED4DA", "#63E6BE"],
            legend=False,
            ax=ax,
        )
        ax.set_title("Rata-rata Pengeluaran: Non-Payday vs Payday")
        ax.set_xlabel("")
        ax.set_ylabel("Rata-rata Nominal")
        plt.tight_layout()
        st.pyplot(fig)

st.divider()

# =========================
# 7. Tren Arus Kas Bulanan
# =========================
st.subheader("3. Tren Pemasukan & Pengeluaran Bulanan")

monthly_trend = (
    filtered_df.groupby(["year_month", "transaction_type"])["amount"]
    .sum()
    .unstack(fill_value=0)
    .reset_index()
)

fig, ax = plt.subplots(figsize=(12, 4.5))
if "Income" in monthly_trend.columns:
    ax.plot(
        monthly_trend["year_month"], monthly_trend["Income"],
        marker="o", label="Income", color="#6BAED6", linewidth=2
    )
if "Expense" in monthly_trend.columns:
    ax.plot(
        monthly_trend["year_month"], monthly_trend["Expense"],
        marker="o", label="Expense", color="#F28B82", linewidth=2
    )

ax.set_title("Tren Arus Kas Bulanan (2021–2024)")
ax.set_xlabel("Bulan")
ax.set_ylabel("Total Nominal")
plt.xticks(rotation=45, ha="right")
ax.legend()
plt.tight_layout()
st.pyplot(fig)

st.divider()

# =========================
# 8. Interpretasi & Rekomendasi
# =========================
st.subheader("4. Interpretasi & Rekomendasi (Terkait Masalah Bisnis)")

cut_pct = st.slider(
    "Simulasi pemangkasan kategori teratas (%)",
    min_value=5,
    max_value=40,
    value=15,
    step=5,
)

insights = build_business_insights(
    expense_df, total_income, total_expense, saving_rate, cut_pct=cut_pct
)

st.markdown(f"**Ringkasan Utama:** {insights['headline']}")
for item in insights["items"]:
    text = f"**[{item['problem']}]** {item['answer']}"
    if item["level"] == "warning":
        st.warning(text)
    elif item["level"] == "error":
        st.error(text)
    elif item["level"] == "success":
        st.success(text)
    else:
        st.info(text)

top3_exp = (
    expense_df.groupby(["category", "budget_group"])["amount"]
    .sum()
    .sort_values(ascending=False)
    .head(3)
    .reset_index()
)
top3_exp["Share Pengeluaran (%)"] = top3_exp["amount"] / total_expense * 100
top3_exp[f"Estimasi Hemat ({cut_pct}%)"] = np.where(
    top3_exp["budget_group"] == "Wants",
    top3_exp["amount"] * (cut_pct / 100.0),
    0.0,
)

st.dataframe(
    top3_exp.rename(columns={
        "category": "Kategori",
        "budget_group": "Kelompok 50/30/20",
        "amount": "Total Pengeluaran",
    }).style.format({
        "Total Pengeluaran": "{:,.0f}",
        "Share Pengeluaran (%)": "{:.1f}%",
        f"Estimasi Hemat ({cut_pct}%)": "{:,.0f}",
    }),
    width="stretch",
)

with st.expander("Lihat Tabel Data Transaksi (Hasil Cleaning)"):
    st.dataframe(filtered_df.head(200), width="stretch")
