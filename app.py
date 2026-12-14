import base64
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Tanımlayıcı İstatistikler — EDA ve Spor Yaralanma Kaygısı",
    layout="wide",
)

# 6 boyut için pastel palet
PASTEL_SUTUN_6 = ["#f497b6", "#fde073", "#7cc6fe", "#c8b6ff", "#fbc490", "#8ce0b3"]

# K1-K8 için 1 adet pastel yeşil (#8ce0b3) içeren, karışmayan pastel palet
PASTEL_SUTUN_8 = [
    "#f497b6",  # K1: Pastel pembe
    "#fde073",  # K2: Pastel sarı
    "#7cc6fe",  # K3: Pastel mavi
    "#c8b6ff",  # K4: Pastel lavanta
    "#fbc490",  # K5: Pastel şeftali
    "#8ce0b3",  # K6: Pastel yeşil (1 adet)
    "#f9b5d0",  # K7: Pudra pembe
    "#d8b4fe",  # K8: Yumuşak leylak
]

COLOR_ERKEK = "#7cc6fe"       # Pastel mavi
COLOR_KADIN = "#f497b6"       # Pastel tatlı pembe
COLOR_AEROBIK = "#7cc6fe"     # Aerobik EDA: Gök mavisi
COLOR_ANAEROBIK = "#b8a9ff"   # Anaerobik EDA: Yumuşak leylak
COLOR_TREND = "#3730a3"       # Koyu indigo-mor eğilim çizgisi


def fmt_tr(val, decimals=2):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return ""
    return f"{val:.{decimals}f}".replace(".", ",")


def img_file_to_data_uri(candidates):
    base = Path(__file__).parent
    for name in candidates:
        p = base / name
        if p.exists():
            ext = p.suffix.lower().lstrip(".")
            mime = "image/jpeg" if ext in ["jpg", "jpeg"] else "image/png"
            b64 = base64.b64encode(p.read_bytes()).decode("utf-8")
            return f"data:{mime};base64,{b64}"
    return None


def get_header_logos():
    fallback = ["msku_logo.png", "logo.png", "msku_logo.jpg", "logo.jpg"]
    left_uri = img_file_to_data_uri(["sol_logo.png", "left_logo.png"] + fallback)
    right_uri = img_file_to_data_uri(["sag_logo.png", "right_logo.png"] + fallback)
    return left_uri, right_uri


st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #f3f7fc 0%, #fafbfe 55%, #f2f6fb 100%);
        color: #0f172a;
    }
    .block-container {
        padding-top: 2.4rem;
        padding-bottom: 1.8rem;
        max-width: 98%;
    }
    .top-header-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        border-bottom: 3px solid #60a5fa;
        margin-top: 18px;
        padding-top: 12px;
        padding-bottom: 12px;
        margin-bottom: 14px;
    }
    .top-header-title {
        flex: 1;
        text-align: center;
        color: #0f172a;
        font-size: 27px;
        font-weight: 800;
        line-height: 1.25;
        margin-top: 8px;
    }
    .top-header-logo {
        height: 102px;
        width: auto;
        max-width: 140px;
        object-fit: contain;
        flex-shrink: 0;
        margin-top: 12px;
    }
    .section-head {
        text-align: center;
        color: #1e3a8a;
        font-size: 25px;
        font-weight: 800;
        text-decoration: underline;
        margin-top: 10px;
        margin-bottom: 12px;
    }
    .kpi-blue-card {
        background-color: #b7d7fb;
        border: 1.5px solid #7ab2f5;
        border-radius: 8px;
        padding: 13px 10px;
        text-align: center;
        box-shadow: 0 2px 5px rgba(30, 58, 138, 0.06);
    }
    .kpi-blue-title {
        font-size: 17px;
        font-weight: 800;
        text-decoration: underline;
        color: #0f294a;
        margin-bottom: 6px;
    }
    .kpi-blue-val {
        font-size: 30px;
        font-weight: 900;
        color: #071629;
        line-height: 1.15;
    }
    .matrix-box {
        overflow-x: auto;
        background: #ffffff;
        border: 1.5px solid #cbd5e1;
        border-radius: 8px;
        padding: 8px;
        margin-bottom: 16px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
    }
    table.pbi-tbl {
        width: 100%;
        border-collapse: collapse;
        font-size: 16px;
        text-align: center;
    }
    table.pbi-tbl th, table.pbi-tbl td {
        border: 1px solid #cbd5e1;
        padding: 8px 10px;
        white-space: nowrap;
        text-align: center;
        background-color: #ffffff;
    }
    table.pbi-tbl th.g-hdr {
        text-align: center;
        background-color: #e6f0fc;
        color: #0f172a;
        font-weight: 800;
        font-size: 16px;
    }
    table.pbi-tbl th.s-hdr {
        text-align: center;
        background-color: #f8fafc;
        color: #1e293b;
        font-weight: 800;
        font-size: 15px;
    }
    table.pbi-tbl td.row-lbl {
        text-align: left;
        font-weight: 800;
        color: #0f172a;
        background-color: #ffffff;
        font-size: 16px;
    }
    table.pbi-tbl td.avg-cell {
        text-align: center;
        font-weight: 700;
        color: #1e3a8a;
        background-color: #ffffff;
    }
    table.pbi-tbl td.cnt-cell {
        text-align: center;
        font-weight: 800;
        color: #0f172a;
        background-color: #ffffff;
    }
    table.pbi-tbl tr.tot-tr td {
        text-align: center;
        background-color: #dcebfa;
        font-weight: 900;
        color: #071629;
        border-top: 2px solid #60a5fa;
    }
    table.pbi-tbl tr.tot-tr td.row-lbl {
        text-align: left;
        background-color: #dcebfa;
    }
    div[data-testid="stSelectbox"] label p {
        font-size: 17px !important;
        font-weight: 800 !important;
        color: #0f172a !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        font-size: 16px !important;
        font-weight: 600 !important;
        background-color: #ffffff !important;
        border-color: #cbd5e1 !important;
        caret-color: transparent !important;
    }
    div[data-testid="stSelectbox"] input {
        caret-color: transparent !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def read_csv_smart(csv_path):
    encodings = ["utf-8-sig", "cp1254", "iso-8859-9", "latin1"]
    for sep in [";", "\t", ","]:
        for enc in encodings:
            try:
                temp = pd.read_csv(csv_path, sep=sep, encoding=enc)
                temp.columns = [str(c).replace("\ufeff", "").strip() for c in temp.columns]
                if len(temp.columns) > 5:
                    return temp
            except Exception:
                continue

    for enc in encodings:
        try:
            temp = pd.read_csv(csv_path, sep=None, engine="python", encoding=enc)
            temp.columns = [str(c).replace("\ufeff", "").strip() for c in temp.columns]
            if len(temp.columns) > 5:
                return temp
        except Exception:
            continue

    df = pd.read_csv(
        csv_path, sep=";", encoding="utf-8", encoding_errors="replace", on_bad_lines="skip"
    )
    df.columns = [str(c).replace("\ufeff", "").strip() for c in df.columns]
    return df


@st.cache_data
def load_csv():
    csv_path = Path(__file__).parent / "veri.csv"
    if not csv_path.exists():
        raise FileNotFoundError("'veri.csv' dosyası bulunamadı.")

    df = read_csv_smart(csv_path)

    rename_map = {}
    for col in df.columns:
        low = (
            col.lower()
            .replace("ı", "i")
            .replace("ğ", "g")
            .replace("ü", "u")
            .replace("ş", "s")
            .replace("ö", "o")
            .replace("ç", "c")
        )
        if low in ["cinsiyet", "gender", "sex"]:
            rename_map[col] = "Cinsiyet"
        elif low in ["yas", "age"]:
            rename_map[col] = "Yaş"
        elif low in ["yas grubu", "yas_grubu", "age_group"]:
            rename_map[col] = "Yaş Grubu"
        elif low in ["bki", "bmi"]:
            rename_map[col] = "BKI"
        elif low in ["bki grubu", "bki_grubu", "bmi_group"]:
            rename_map[col] = "BKI Grubu"
        elif low in ["kaygi grubu", "kaygi_grubu"]:
            rename_map[col] = "Kaygı Grubu"
    if rename_map:
        df = df.rename(columns=rename_map)

    num_cols = (
        ["Yaş", "Boy", "Kilo", "BKI"]
        + [f"YK{i}" for i in range(1, 20)]
        + [
            "YK_Yetenek_Kaybi", "YK_Zayif_Algilanma", "YK_Aci_Cekme",
            "YK_Hayal_Kirikligi", "YK_Sosyal_Destek_Kaybi", "YK_Yeniden_Yaralanma",
            "YK_Toplam", "YK_Ortalama",
            "K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8",
            "Keyif_Toplam", "Keyif_Ortalama",
            "Aer_EDA_Aktif", "Aer_EDA_Soguma", "Aer_EDA_Dinlenme",
            "Ana_EDA_Aktif", "Ana_EDA_Soguma", "Ana_EDA_Dinlenme",
            "Faz_EDA_Aktif", "Faz_EDA_Soguma", "Faz_EDA_Dinlenme",
            "Genel_Aer_EDA_Ort", "Genel_Ana_EDA_Ort", "Genel_EDA_Ort",
        ]
    )
    for col in num_cols:
        if col in df.columns:
            if df[col].dtype == object:
                df[col] = df[col].astype(str).str.replace(",", ".", regex=False).str.strip()
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "Yaş Grubu" not in df.columns and "Yaş" in df.columns:
        df["Yaş Grubu"] = np.where(df["Yaş"] <= 24, "18-24", "25+")

    if "Kaygı Grubu" not in df.columns and "YK_Toplam" in df.columns:
        med = df["YK_Toplam"].median()
        if pd.notna(med):
            df["Kaygı Grubu"] = np.where(df["YK_Toplam"] >= med, "Kaygı yüksek", "Kaygı düşük")

    subscale_map = {
        "Acı Çekme": ("YK_Aci_Cekme", ["YK7", "YK8", "YK9"], 3.0),
        "Hayal Kırıklığı": ("YK_Hayal_Kirikligi", ["YK10", "YK11", "YK12"], 3.0),
        "Sosyal Destek Kaybı": ("YK_Sosyal_Destek_Kaybi", ["YK13", "YK14", "YK15"], 3.0),
        "Yeniden Yaralanma": ("YK_Yeniden_Yaralanma", ["YK16", "YK17", "YK18", "YK19"], 4.0),
        "Yetenek Kaybı": ("YK_Yetenek_Kaybi", ["YK1", "YK2", "YK3"], 3.0),
        "Zayıf Algılanma": ("YK_Zayif_Algilanma", ["YK4", "YK5", "YK6"], 3.0),
    }
    for label, (col_sum, items, n_items) in subscale_map.items():
        if col_sum in df.columns:
            df[label] = df[col_sum] / n_items
        elif all(it in df.columns for it in items):
            df[label] = df[items].mean(axis=1)

    return df


def resolve_eda_series(sub_df, egz_turu, faz):
    faz_map = {"Aktif": "Aktif", "Soğuma": "Soguma", "Dinlenme": "Dinlenme"}
    f_key = faz_map.get(faz)

    if egz_turu == "Aerobik":
        if f_key and f"Aer_EDA_{f_key}" in sub_df.columns:
            return sub_df[f"Aer_EDA_{f_key}"]
        if "Genel_Aer_EDA_Ort" in sub_df.columns:
            return sub_df["Genel_Aer_EDA_Ort"]
        cols = [c for c in ["Aer_EDA_Aktif", "Aer_EDA_Soguma", "Aer_EDA_Dinlenme"] if c in sub_df.columns]
        return sub_df[cols].mean(axis=1) if cols else pd.Series(index=sub_df.index, dtype=float)

    if egz_turu == "Anaerobik":
        if f_key and f"Ana_EDA_{f_key}" in sub_df.columns:
            return sub_df[f"Ana_EDA_{f_key}"]
        if "Genel_Ana_EDA_Ort" in sub_df.columns:
            return sub_df["Genel_Ana_EDA_Ort"]
        cols = [c for c in ["Ana_EDA_Aktif", "Ana_EDA_Soguma", "Ana_EDA_Dinlenme"] if c in sub_df.columns]
        return sub_df[cols].mean(axis=1) if cols else pd.Series(index=sub_df.index, dtype=float)

    if f_key and f"Faz_EDA_{f_key}" in sub_df.columns:
        return sub_df[f"Faz_EDA_{f_key}"]
    if f_key:
        cands = [c for c in [f"Aer_EDA_{f_key}", f"Ana_EDA_{f_key}"] if c in sub_df.columns]
        if cands:
            return sub_df[cands].mean(axis=1)
    if "Genel_EDA_Ort" in sub_df.columns:
        return sub_df["Genel_EDA_Ort"]
    cands = [c for c in ["Genel_Aer_EDA_Ort", "Genel_Ana_EDA_Ort"] if c in sub_df.columns]
    return sub_df[cands].mean(axis=1) if cands else pd.Series(index=sub_df.index, dtype=float)


df = load_csv()

left_logo, right_logo = get_header_logos()
left_html = f"<img src='{left_logo}' class='top-header-logo' alt='Logo Sol'/>" if left_logo else ""
right_html = f"<img src='{right_logo}' class='top-header-logo' alt='Logo Sağ'/>" if right_logo else ""
st.markdown(
    "<div class='top-header-row'>"
    f"{left_html}"
    "<div class='top-header-title'>Aerobik ve Anerobik Egzersiz Sırasında Elektrodermal Aktivite (EDA) "
    "ile Spor Yaralanması Kaygısı Arasındaki İlişki</div>"
    f"{right_html}"
    "</div>",
    unsafe_allow_html=True,
)

if "Cinsiyet" not in df.columns:
    st.error("CSV dosyasında 'Cinsiyet' sütunu bulunamadı.")
    st.write(list(df.columns))
    st.stop()

f1, f2, f3, f4 = st.columns(4, gap="medium")


def make_filter(container, col_name):
    if col_name not in df.columns:
        return "Tümü"
    vals = df[col_name].dropna().astype(str).str.strip()
    vals = vals[vals != ""]
    opts = ["Tümü"] + sorted(vals.unique().tolist())
    return container.selectbox(col_name, opts, index=0)


f_cinsiyet = make_filter(f1, "Cinsiyet")
f_yas = make_filter(f2, "Yaş Grubu")
f_kaygi = make_filter(f3, "Kaygı Grubu")
f_bki = make_filter(f4, "BKI Grubu")

f5, f6 = st.columns(2, gap="medium")
f_egz = f5.selectbox("Egzersiz Türü", ["Tümü", "Aerobik", "Anaerobik"], index=0)
f_faz = f6.selectbox("Faz", ["Tümü", "Aktif", "Soğuma", "Dinlenme"], index=0)

filtreli = df.copy()
if f_cinsiyet != "Tümü":
    filtreli = filtreli[filtreli["Cinsiyet"].astype(str).str.strip() == f_cinsiyet]
if f_yas != "Tümü" and "Yaş Grubu" in filtreli.columns:
    filtreli = filtreli[filtreli["Yaş Grubu"].astype(str).str.strip() == f_yas]
if f_kaygi != "Tümü" and "Kaygı Grubu" in filtreli.columns:
    filtreli = filtreli[filtreli["Kaygı Grubu"].astype(str).str.strip() == f_kaygi]
if f_bki != "Tümü" and "BKI Grubu" in filtreli.columns:
    filtreli = filtreli[filtreli["BKI Grubu"].astype(str).str.strip() == f_bki]

secili_eda = resolve_eda_series(filtreli, f_egz, f_faz)

n_kisi = len(filtreli)
eda_val = (
    fmt_tr(secili_eda.mean(), 2)
    if n_kisi and len(secili_eda) and secili_eda.notna().any()
    else "0,00"
)
kaygi_val = (
    fmt_tr(filtreli["YK_Toplam"].mean(), 2)
    if n_kisi and "YK_Toplam" in filtreli.columns and filtreli["YK_Toplam"].notna().any()
    else "0,00"
)
keyif_val = (
    fmt_tr(filtreli["Keyif_Ortalama"].mean(), 2)
    if n_kisi and "Keyif_Ortalama" in filtreli.columns and filtreli["Keyif_Ortalama"].notna().any()
    else "0,00"
)

k1, k2, k3, k4 = st.columns(4, gap="medium")
for col_box, (baslik, deger) in zip(
    [k1, k2, k3, k4],
    [
        ("Katılımcı Sayısı", str(n_kisi)),
        ("Ortalama EDA", eda_val),
        ("Ortalama Yaralanma Kaygısı", kaygi_val),
        ("Keyif_Ortalama", keyif_val),
    ],
):
    col_box.markdown(
        f"<div class='kpi-blue-card'><div class='kpi-blue-title'>{baslik}</div>"
        f"<div class='kpi-blue-val'>{deger}</div></div>",
        unsafe_allow_html=True,
    )

st.markdown("<div class='section-head'>Tanımlayıcı İstatistikler</div>", unsafe_allow_html=True)

if filtreli.empty:
    st.warning("Seçili filtrelere uygun kayıt bulunamadı.")
    st.stop()

bki_groups = ["Fazla Kilolu", "Normal", "Obez", "Zayıf"]
genders_to_show = [g for g in ["Erkek", "Kadın"] if g in filtreli["Cinsiyet"].astype(str).str.strip().unique()]
if not genders_to_show:
    genders_to_show = sorted(filtreli["Cinsiyet"].dropna().astype(str).str.strip().unique().tolist())

grp_headers = "".join(
    [f"<th class='g-hdr' colspan='3'>{g}</th>" for g in bki_groups]
    + ["<th class='g-hdr' colspan='3'>Toplam</th>"]
)
sub_headers = "".join(
    [
        "<th class='s-hdr'>Kişi</th><th class='s-hdr'>Yaş Ort.</th><th class='s-hdr'>BKI Ort.</th>"
        for _ in range(len(bki_groups) + 1)
    ]
)


def build_cells(sub_df):
    parts = []
    for b in bki_groups:
        sb = sub_df[sub_df["BKI Grubu"].astype(str).str.strip() == b] if "BKI Grubu" in sub_df else pd.DataFrame()
        if len(sb) == 0:
            parts.append("<td></td><td class='avg-cell'></td><td class='avg-cell'></td>")
        else:
            yas_s = fmt_tr(sb["Yaş"].mean(), 2) if "Yaş" in sb else ""
            bki_s = fmt_tr(sb["BKI"].mean(), 2) if "BKI" in sb else ""
            parts.append(
                f"<td class='cnt-cell'>{len(sb)}</td>"
                f"<td class='avg-cell'>{yas_s}</td>"
                f"<td class='avg-cell'>{bki_s}</td>"
            )
    yas_tot = fmt_tr(sub_df["Yaş"].mean(), 2) if len(sub_df) and "Yaş" in sub_df else ""
    bki_tot = fmt_tr(sub_df["BKI"].mean(), 2) if len(sub_df) and "BKI" in sub_df else ""
    parts.append(
        f"<td class='cnt-cell'>{len(sub_df)}</td>"
        f"<td class='avg-cell'>{yas_tot}</td>"
        f"<td class='avg-cell'>{bki_tot}</td>"
    )
    return "".join(parts)


body_rows = []
for g in genders_to_show:
    sg = filtreli[filtreli["Cinsiyet"].astype(str).str.strip() == g]
    body_rows.append(f"<tr><td class='row-lbl'>{g}</td>{build_cells(sg)}</tr>")
body_rows.append(f"<tr class='tot-tr'><td class='row-lbl'>Toplam</td>{build_cells(filtreli)}</tr>")

matrix_html = (
    "<div class='matrix-box'><table class='pbi-tbl'><thead>"
    f"<tr><th class='g-hdr' rowspan='2'>Cinsiyet / Boy Kitle İndeksi</th>{grp_headers}</tr>"
    f"<tr>{sub_headers}</tr>"
    "</thead><tbody>"
    + "".join(body_rows)
    + "</tbody></table></div>"
)
st.markdown(matrix_html, unsafe_allow_html=True)

g_top_l, g_top_r = st.columns(2, gap="large")

with g_top_l:
    kaygi_1_5 = [
        c for c in [
            "Acı Çekme", "Hayal Kırıklığı", "Sosyal Destek Kaybı",
            "Yeniden Yaralanma", "Yetenek Kaybı", "Zayıf Algılanma",
        ] if c in filtreli.columns
    ]
    if kaygi_1_5:
        df_k = (
            filtreli.groupby("Cinsiyet", as_index=False)[kaygi_1_5]
            .mean()
            .melt(id_vars="Cinsiyet", var_name="Boyut", value_name="Ortalama")
        )
        fig1 = px.bar(
            df_k,
            x="Ortalama",
            y="Cinsiyet",
            color="Boyut",
            barmode="group",
            orientation="h",
            color_discrete_sequence=PASTEL_SUTUN_6,
            title="Cinsiyete Göre Sporda Yaralanma Kaygısı Ölçeği (6 Boyut)",
        )
        fig1.update_traces(
            texttemplate="%{x:.2f}",
            textposition="outside",
            textfont=dict(size=19, color="#0f172a"),
            marker=dict(line=dict(color="#334155", width=0.9)),
            cliponaxis=False,
        )
        fig1.update_layout(
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            height=520,
            bargap=0.14,
            bargroupgap=0.10,
            font=dict(size=16, color="#0f172a"),
            title_font=dict(size=20, color="#1e3a8a"),
            xaxis=dict(range=[0, 5.6], dtick=1, title="", tickfont=dict(size=15)),
            yaxis=dict(title="", tickfont=dict(size=17)),
            legend=dict(orientation="h", y=-0.20, x=0.5, xanchor="center", font=dict(size=14)),
            margin=dict(l=15, r=65, t=58, b=90),
        )
        st.plotly_chart(fig1, use_container_width=True, key="fig1_kaygi")

with g_top_r:
    keyif_cols = [c for c in ["K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8"] if c in filtreli.columns]
    if keyif_cols:
        df_e = (
            filtreli.groupby("Cinsiyet", as_index=False)[keyif_cols]
            .mean()
            .melt(id_vars="Cinsiyet", var_name="Madde", value_name="Ortalama")
        )
        fig2 = px.bar(
            df_e,
            x="Ortalama",
            y="Cinsiyet",
            color="Madde",
            barmode="group",
            orientation="h",
            color_discrete_sequence=PASTEL_SUTUN_8,
            title="Cinsiyete Göre Egzersiz Keyfi Ölçeği (K1–K8)",
        )
        fig2.update_traces(
            texttemplate="%{x:.2f}",
            textposition="outside",
            textfont=dict(size=20, color="#0f172a"),
            marker=dict(line=dict(color="#334155", width=0.9)),
            cliponaxis=False,
        )
        fig2.update_layout(
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            height=540,
            bargap=0.12,
            bargroupgap=0.08,
            font=dict(size=16, color="#0f172a"),
            title_font=dict(size=20, color="#1e3a8a"),
            xaxis=dict(range=[0, 7.8], dtick=1, title="", tickfont=dict(size=15)),
            yaxis=dict(title="", tickfont=dict(size=17)),
            legend=dict(orientation="h", y=-0.20, x=0.5, xanchor="center", font=dict(size=14)),
            margin=dict(l=15, r=70, t=58, b=90),
        )
        st.plotly_chart(fig2, use_container_width=True, key="fig2_keyif")

g_bot_l, g_bot_r = st.columns(2, gap="large")

with g_bot_l:
    faz_map = {"Aktif": "Aktif", "Soğuma": "Soguma", "Dinlenme": "Dinlenme"}
    f_key = faz_map.get(f_faz)
    fig3 = None
    max_e = 18.0

    if "Yaş Grubu" in filtreli.columns:
        if f_key:
            if f_egz == "Aerobik" and f"Aer_EDA_{f_key}" in filtreli.columns:
                col_use = f"Aer_EDA_{f_key}"
                g_m = filtreli.groupby(["Yaş Grubu", "Cinsiyet"], as_index=False)[col_use].mean()
                g_m["Grup"] = g_m["Yaş Grubu"].astype(str) + " | " + g_m["Cinsiyet"].astype(str)
                g_m["Seri"] = f"Aerobik ({f_faz})"
                fig3 = px.bar(
                    g_m, x="Grup", y=col_use, color="Seri", barmode="group",
                    color_discrete_sequence=[COLOR_AEROBIK],
                    title=f"Yaş Grubu ve Cinsiyete Göre Aerobik EDA ({f_faz})",
                )
                max_e = g_m[col_use].max() if not g_m.empty else 18.0
            elif f_egz == "Anaerobik" and f"Ana_EDA_{f_key}" in filtreli.columns:
                col_use = f"Ana_EDA_{f_key}"
                g_m = filtreli.groupby(["Yaş Grubu", "Cinsiyet"], as_index=False)[col_use].mean()
                g_m["Grup"] = g_m["Yaş Grubu"].astype(str) + " | " + g_m["Cinsiyet"].astype(str)
                g_m["Seri"] = f"Anaerobik ({f_faz})"
                fig3 = px.bar(
                    g_m, x="Grup", y=col_use, color="Seri", barmode="group",
                    color_discrete_sequence=[COLOR_ANAEROBIK],
                    title=f"Yaş Grubu ve Cinsiyete Göre Anaerobik EDA ({f_faz})",
                )
                max_e = g_m[col_use].max() if not g_m.empty else 18.0
            else:
                pairs = []
                if f"Aer_EDA_{f_key}" in filtreli.columns:
                    pairs.append((f"Aerobik ({f_faz})", f"Aer_EDA_{f_key}"))
                if f"Ana_EDA_{f_key}" in filtreli.columns:
                    pairs.append((f"Anaerobik ({f_faz})", f"Ana_EDA_{f_key}"))
                if pairs:
                    rows_p = []
                    for s_lbl, c_nm in pairs:
                        gm = filtreli.groupby(["Yaş Grubu", "Cinsiyet"], as_index=False)[c_nm].mean()
                        for _, r in gm.iterrows():
                            rows_p.append({
                                "Grup": f"{r['Yaş Grubu']} | {r['Cinsiyet']}",
                                "Seri": s_lbl,
                                "Ortalama_EDA": float(r[c_nm]),
                            })
                    df_p = pd.DataFrame(rows_p)
                    fig3 = px.bar(
                        df_p, x="Grup", y="Ortalama_EDA", color="Seri", barmode="group",
                        color_discrete_sequence=[COLOR_AEROBIK, COLOR_ANAEROBIK],
                        title=f"Yaş Grubu ve Cinsiyete Göre EDA Ortalaması ({f_faz})",
                    )
                    max_e = df_p["Ortalama_EDA"].max() if not df_p.empty else 18.0
        else:
            pairs = []
            if f_egz in ["Tümü", "Aerobik"] and "Genel_Aer_EDA_Ort" in filtreli.columns:
                pairs.append(("Aerobik", "Genel_Aer_EDA_Ort"))
            if f_egz in ["Tümü", "Anaerobik"] and "Genel_Ana_EDA_Ort" in filtreli.columns:
                pairs.append(("Anaerobik", "Genel_Ana_EDA_Ort"))
            if pairs:
                rows_p = []
                for s_lbl, c_nm in pairs:
                    gm = filtreli.groupby(["Yaş Grubu", "Cinsiyet"], as_index=False)[c_nm].mean()
                    for _, r in gm.iterrows():
                        rows_p.append({
                            "Grup": f"{r['Yaş Grubu']} | {r['Cinsiyet']}",
                            "Seri": s_lbl,
                            "Ortalama_EDA": float(r[c_nm]),
                        })
                df_p = pd.DataFrame(rows_p)
                cmap = {"Aerobik": COLOR_AEROBIK, "Anaerobik": COLOR_ANAEROBIK}
                fig3 = px.bar(
                    df_p, x="Grup", y="Ortalama_EDA", color="Seri", barmode="group",
                    color_discrete_map=cmap,
                    title="Yaş Grubu ve Cinsiyete Göre Aerobik ve Anaerobik EDA Ortalaması",
                )
                max_e = df_p["Ortalama_EDA"].max() if not df_p.empty else 18.0

    if fig3 is not None:
        fig3.update_traces(
            texttemplate="%{y:.1f}",
            textposition="outside",
            textfont=dict(size=16, color="#0f172a"),
            marker=dict(line=dict(color="#334155", width=0.9)),
            cliponaxis=False,
        )
        fig3.update_layout(
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            height=420,
            bargap=0.25,
            bargroupgap=0.14,
            font=dict(size=15, color="#0f172a"),
            title=dict(
                text=fig3.layout.title.text,
                font=dict(size=19, color="#1e3a8a"),
            ),
            xaxis=dict(title="", tickfont=dict(size=14)),
            yaxis=dict(range=[0, max(5.0, float(max_e) * 1.2)], title="Ortalama EDA", tickfont=dict(size=14)),
            legend=dict(title="", orientation="h", y=-0.22, x=0.5, xanchor="center", font=dict(size=14)),
            margin=dict(l=15, r=20, t=56, b=85),
        )
        st.plotly_chart(
            fig3,
            use_container_width=True,
            key=f"fig3_{f_cinsiyet}_{f_yas}_{f_kaygi}_{f_bki}_{f_egz}_{f_faz}",
        )

with g_bot_r:
    if "YK_Toplam" in filtreli.columns:
        sub_sc = pd.DataFrame({
            "EDA_X": secili_eda,
            "YK_Toplam": filtreli["YK_Toplam"],
            "Cinsiyet": filtreli["Cinsiyet"],
        }).dropna(subset=["EDA_X", "YK_Toplam"])

        fig4 = go.Figure()

        for cins, grp_df in sub_sc.groupby("Cinsiyet"):
            c_str = str(cins).strip()
            pt_color = COLOR_KADIN if c_str.lower().startswith("kad") else COLOR_ERKEK
            fig4.add_trace(
                go.Scatter(
                    x=grp_df["EDA_X"],
                    y=grp_df["YK_Toplam"],
                    mode="markers",
                    name=c_str,
                    marker=dict(
                        color=pt_color,
                        size=10,
                        opacity=0.95,
                        line=dict(color="#334155", width=1),
                    ),
                    hovertemplate=(
                        f"Cinsiyet: {c_str}<br>EDA: %{{x:.2f}}<br>"
                        "Yaralanma Kaygısı: %{y:.2f}<extra></extra>"
                    ),
                )
            )

        if len(sub_sc) >= 2 and sub_sc["EDA_X"].nunique() > 1:
            slope, intercept = np.polyfit(sub_sc["EDA_X"], sub_sc["YK_Toplam"], 1)
            x_line = np.linspace(sub_sc["EDA_X"].min(), sub_sc["EDA_X"].max(), 50)
            y_line = slope * x_line + intercept
            fig4.add_trace(
                go.Scatter(
                    x=x_line,
                    y=y_line,
                    mode="lines",
                    name="Eğilim Çizgisi",
                    line=dict(color=COLOR_TREND, width=4.0),
                )
            )

        x_lbl = "Genel EDA Ortalaması"
        if f_egz != "Tümü" or f_faz != "Tümü":
            parcalar = [p for p in [f_egz if f_egz != "Tümü" else "", f_faz if f_faz != "Tümü" else ""] if p]
            x_lbl = f"EDA Ortalaması ({' - '.join(parcalar)})"

        fig4.update_layout(
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            height=420,
            title=dict(
                text="EDA ve Yaralanma Kaygısı Dağılım Grafiği",
                font=dict(size=19, color="#1e3a8a"),
            ),
            font=dict(size=15, color="#0f172a"),
            xaxis=dict(title=x_lbl, tickfont=dict(size=14)),
            yaxis=dict(title="Yaralanma Kaygısı (YK_Toplam)", tickfont=dict(size=14)),
            legend=dict(orientation="h", y=-0.22, x=0.5, xanchor="center", font=dict(size=14)),
            margin=dict(l=15, r=20, t=56, b=85),
        )
        st.plotly_chart(
            fig4,
            use_container_width=True,
            key=f"fig4_{f_cinsiyet}_{f_yas}_{f_kaygi}_{f_bki}_{f_egz}_{f_faz}",
        )
