import base64
import hmac
import io
import json
import re
import time
from datetime import date
import streamlit as st
from PIL import Image

try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

st.set_page_config(
    page_title="Live Insight Report Builder (TikTok & Shopee)",
    page_icon="📊",
    layout="wide",
)

# ==========================================
# SECURITY LAYER: 1 PASSWORD PINTU + SECRETS
# ==========================================

def get_secret_safe(key_name: str, default_val: str = "") -> str:
    try:
        return str(st.secrets.get(key_name, default_val)).strip()
    except Exception:
        return default_val


def check_password_gate():
    expected_pw = get_secret_safe("APP_PASSWORD")
    if not expected_pw:
        return

    if st.session_state.get("authenticated", False):
        return

    st.markdown(
        """
        <div style="max-width: 420px; margin: 4rem auto 1rem auto; padding: 1.8rem;
                    background: linear-gradient(135deg, #0F172A 0%, #311042 100%);
                    border-radius: 16px; color: #FFFFFF; border-left: 5px solid #25F4EE;
                    box-shadow: 0 10px 25px rgba(15, 23, 42, 0.2);">
            <h2 style="margin:0 0 0.4rem 0; color:#FFFFFF;">Live Operations Access</h2>
            <p style="margin:0; font-size:0.9rem; color:#CBD5E1;">
                Masukkan password tim untuk membuka Live Insight Report Builder.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_l, col_m, col_r = st.columns([1, 1.4, 1])
    with col_m:
        with st.form("login_gate_form"):
            pw_input = st.text_input("Password Akses", type="password")
            submitted = st.form_submit_button("Masuk Aplikasi", type="primary", use_container_width=True)
            if submitted:
                if hmac.compare_digest(pw_input, expected_pw):
                    st.session_state["authenticated"] = True
                    st.rerun()
                else:
                    st.error("Password salah. Coba lagi.")
    st.stop()


check_password_gate()

# ==========================================
# CUSTOM CSS: COLORFUL LIVE STUDIO UI
# ==========================================

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(160deg, #F4F7FE 0%, #FDF2F8 55%, #ECFEFF 100%);
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E1B4B 100%);
        color: #F8FAFC;
    }
    section[data-testid="stSidebar"] * {
        color: #F1F5F9 !important;
    }
    section[data-testid="stSidebar"] input {
        color: #0F172A !important;
        background-color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] code {
        color: #25F4EE !important;
        background-color: rgba(255, 255, 255, 0.12) !important;
        border: 1px solid rgba(37, 244, 238, 0.35);
    }

    .hero-banner {
        background: linear-gradient(120deg, #0F172A 0%, #311042 50%, #BE123C 100%);
        padding: 1.5rem 2rem;
        border-radius: 16px;
        color: #FFFFFF;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 25px rgba(190, 18, 60, 0.18);
        border-left: 6px solid #25F4EE;
    }
    .hero-banner.shopee-theme {
        background: linear-gradient(120deg, #1E1B4B 0%, #9A3412 52%, #EE4D2D 100%);
        box-shadow: 0 10px 25px rgba(238, 77, 45, 0.22);
        border-left: 6px solid #FDBA74;
    }
    .hero-banner h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #FFFFFF;
    }
    .hero-banner p {
        margin: 0.35rem 0 0 0;
        font-size: 0.94rem;
        color: #E2E8F0;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(37, 244, 238, 0.18);
        border: 1px solid #25F4EE;
        color: #25F4EE;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        margin-bottom: 0.55rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .hero-banner.shopee-theme .hero-badge {
        background: rgba(254, 215, 170, 0.2);
        border-color: #FED7AA;
        color: #FED7AA;
    }

    .sec-header {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        margin: 1.35rem 0 0.75rem 0;
        padding: 0.6rem 1rem;
        background: #FFFFFF;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        border-left: 5px solid #FE2C55;
    }
    .sec-num {
        background: linear-gradient(135deg, #FE2C55, #FF6B6B);
        color: #FFFFFF;
        font-weight: 800;
        font-size: 0.85rem;
        width: 26px;
        height: 26px;
        border-radius: 8px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }
    .sec-title {
        font-size: 1.08rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
    }

    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
        gap: 0.85rem;
        margin: 0.8rem 0 1.4rem 0;
    }
    .kpi-card {
        background: #FFFFFF;
        border-radius: 14px;
        padding: 1rem 1.1rem;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
        border-top: 4px solid #06B6D4;
    }
    .kpi-card.pink { border-top-color: #FE2C55; }
    .kpi-card.orange { border-top-color: #EE4D2D; }
    .kpi-card.indigo { border-top-color: #6366F1; }
    .kpi-card.amber { border-top-color: #F59E0B; }
    .kpi-card.emerald { border-top-color: #10B981; }
    .kpi-card.violet { border-top-color: #8B5CF6; }

    .kpi-label {
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        color: #64748B;
        letter-spacing: 0.03em;
    }
    .kpi-val {
        font-size: 1.32rem;
        font-weight: 800;
        color: #0F172A;
        margin-top: 0.25rem;
    }
    .kpi-sub {
        font-size: 0.74rem;
        color: #94A3B8;
        margin-top: 0.15rem;
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #FE2C55 0%, #EC4899 50%, #8B5CF6 100%);
        color: #FFFFFF;
        border: none;
        font-weight: 700;
        border-radius: 10px;
        padding: 0.55rem 1.25rem;
        box-shadow: 0 4px 14px rgba(254, 44, 85, 0.28);
    }
    div.stButton > button[kind="primary"]:hover {
        opacity: 0.92;
        color: #FFFFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# HELPER FUNCTIONS: PARSING & FORMATTING
# ==========================================

BULAN_ID = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
}


def format_tanggal_id(d: date) -> str:
    return f"{d.day} {BULAN_ID[d.month]} {d.year}"


def parse_num(val, is_percentage: bool = False) -> float:
    if val is None:
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)

    s = str(val).strip()
    if not s:
        return 0.0

    s = re.sub(r"(?i)rp", "", s)
    s = s.replace("%", "").replace("x", "").replace("X", "").strip()

    multiplier = 1.0
    if s.lower().endswith("m"):
        multiplier = 1_000_000.0
        s = s[:-1].strip()
    elif s.lower().endswith("k"):
        multiplier = 1_000.0
        s = s[:-1].strip()

    if multiplier > 1.0:
        s = s.replace(",", ".")
        try:
            return float(s) * multiplier
        except ValueError:
            return 0.0

    if is_percentage:
        s = s.replace(",", ".")
        try:
            return float(s)
        except ValueError:
            return 0.0

    if "," in s and "." in s:
        if s.rfind(".") > s.rfind(","):
            s = s.replace(",", "")
        else:
            s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        parts = s.split(",")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3):
            s = s.replace(",", "")
        else:
            s = s.replace(",", ".")
    elif "." in s:
        parts = s.split(".")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3):
            s = s.replace(".", "")

    try:
        return float(s)
    except ValueError:
        return 0.0


def fmt_rp(val: float) -> str:
    return f"{round(val):,}".replace(",", ".")


def fmt_int(val: float) -> str:
    return f"{round(val):,}".replace(",", ".")


def fmt_m(val: float) -> str:
    return f"{val / 1_000_000:.2f}M"


def fmt_pct(val: float) -> str:
    if abs(val - round(val)) < 1e-6:
        return f"{int(round(val))}"
    return f"{val:.2f}".rstrip("0").rstrip(".")


def parse_shift_hours(jam_str: str) -> float:
    cleaned = jam_str.replace(":", ".").replace(" ", "")
    match = re.match(r"^(\d{1,2})\.(\d{2})-(\d{1,2})\.(\d{2})$", cleaned)
    if not match:
        return 1.0
    h1, m1, h2, m2 = map(int, match.groups())
    start = h1 + m1 / 60.0
    end = h2 + m2 / 60.0
    if end <= start:
        end += 24.0
    diff = end - start
    return diff if diff > 0 else 1.0


def derive_overall_jam(shift_jams: list[str], fallback: str) -> str:
    valid = []
    for j in shift_jams:
        cleaned = j.replace(":", ".").strip()
        m = re.match(r"^(\d{1,2}\.\d{2})\s*-\s*(\d{1,2}\.\d{2})$", cleaned)
        if m:
            valid.append((m.group(1), m.group(2)))
    if valid:
        return f"{valid[0][0]}-{valid[-1][1]}"
    return fallback


def kategori_skor(avg: float) -> str:
    if avg >= 4.5:
        return "Sangat Baik"
    if avg >= 4.0:
        return "Baik"
    if avg >= 3.0:
        return "Cukup"
    return "Perlu Perbaikan"


def section_badge(num: str, title: str, color: str = "#FE2C55"):
    st.markdown(
        f"""
        <div class="sec-header" style="border-left-color: {color};">
            <span class="sec-num" style="background: {color};">{num}</span>
            <p class="sec-title">{title}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def parse_tiktok_product_text(raw_text: str) -> list[dict]:
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    items = []
    i = 0
    while i < len(lines):
        if re.match(r"^ID:\s*\d+$", lines[i], flags=re.IGNORECASE) and i >= 1:
            name = lines[i - 1]
            j = i + 1
            while j < len(lines) and not re.search(r"\d", lines[j]):
                j += 1
            if j + 6 < len(lines):
                gmv = parse_num(lines[j])
                imp = parse_num(lines[j + 1])
                atc = parse_num(lines[j + 3])
                sold = parse_num(lines[j + 5])
                clicks = parse_num(lines[j + 6])
                items.append({
                    "name": name,
                    "gmv": gmv,
                    "imp": imp,
                    "atc": atc,
                    "sold": sold,
                    "clicks": clicks,
                })
                i = j + 7
                continue
        i += 1
    return items


def parse_shopee_product_text(raw_text: str) -> list[dict]:
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    records = []
    i = 0
    while i + 2 < len(lines):
        line_name = lines[i]
        line_price = lines[i + 1]
        line_metrics = lines[i + 2]

        if re.match(r"(?i)^rp\s*[\d\.,]+$", line_price) and "%" in line_metrics:
            tokens = re.split(r"\t+|\s{2,}", line_metrics.strip())
            if len(tokens) < 5:
                tokens = line_metrics.strip().split()

            if len(tokens) >= 5:
                clicks = parse_num(tokens[0])
                sold = parse_num(tokens[3])
                gmv = parse_num(tokens[4])
                records.append({
                    "name": line_name,
                    "clicks": clicks,
                    "sold": sold,
                    "gmv": gmv,
                })
                i += 3
                continue
        i += 1

    merged = {}
    for rec in records:
        key = re.sub(r"\s+", " ", rec["name"]).strip().lower()
        if key not in merged:
            merged[key] = dict(rec)
        else:
            merged[key]["clicks"] = max(merged[key]["clicks"], rec["clicks"])
            merged[key]["sold"] = max(merged[key]["sold"], rec["sold"])
            merged[key]["gmv"] = max(merged[key]["gmv"], rec["gmv"])

    return list(merged.values())


# ==========================================
# AUTO-EXTRACT SCREENSHOT VIA OPENROUTER VISION (GRATIS)
# ==========================================

TIKTOK_EXTRACTION_PROMPT = """
Kamu adalah parser data dashboard TikTok Live.
User mengunggah gabungan dua jenis screenshot:
A. Screenshot TIKTOK SELLER CENTER (tema terang/putih, berisi Attributed GMV, Est. GMV, Tayangan/Views, Pesanan, Produk Terjual, Tayangan Produk/Impressions, Klik Produk, Suka/Likes, Komentar, Bagikan/Shares, Biaya Iklan/Ads Cost, Sumber Trafik, Profil Penonton/Pembeli, Daftar Produk).
B. Screenshot TIKTOK LIVE CENTER (tema gelap/hitam dengan bagian "Key metrics", berisi Total views, Diamonds, Gifters, New followers, Comments, Likes, Shares, Unique viewers, Active watch viewers, Average watch time, Peak concurrent viewers, Average concurrent viewers).

ATURAN EKSTRAKSI KETAT (WAJIB DIPATUHI):
1. DARI SCREENSHOT LIVE CENTER (TEMA GELAP):
  - HANYA ambil angka dari label "Peak concurrent viewers" dan masukkan ke field "pcu".
  - DILARANG KERAS mengambil Total views, Likes, Comments, Shares, Unique viewers, Average watch time, atau Average concurrent viewers dari screenshot tema gelap ini.
  - Jika tidak ada screenshot tema gelap atau tidak ada label "Peak concurrent viewers", isi "pcu": "".

2. DARI SCREENSHOT SELLER CENTER (TEMA TERANG - SUMBER UTAMA SEMUA DATA LAIN):
  - Pertahankan format angka persis seperti di layar (misal "34,532,924", "15.51M", "846.82K", "43s").
  - Jangan mengarang angka yang tidak terlihat; isi "" jika tidak ada di gambar.
  - "indirect_gmv": Isi dengan angka "Attributed GMV" dari screenshot Seller Center akhir/terbesar (nominal Rupiah penuh).
  - "direct_gmv": Isi dengan angka "Est. GMV" dari screenshot Seller Center akhir/terbesar.
  - "views": Ambil dari "Tayangan" / "Views" di Seller Center akhir/terbesar (ABAIKAN "Penonton" / "Viewers" / "Unique viewers").
  - "avd": Ambil dari "Durasi tonton rata-rata" / "Average watch duration" di Seller Center (misal "43s").
  - "likes", "comments", "shares": Ambil dari "Suka", "Komentar", "Bagikan" di Seller Center.

3. SNAPSHOT OVERVIEW PER SHIFT ("overview_snapshots"):
  - Untuk setiap screenshot Overview Seller Center yang diunggah, ekstrak pasangan {"gmv": "<Attributed GMV>", "views": "<Tayangan/Views>"} ke dalam list "overview_snapshots".

4. TRAFFIC SOURCE & DEMOGRAFI (DARI SELLER CENTER):
  - "fyf_*", "search_*", "other_*", "live_*": Ambil persentase GMV, Impressions/Tayangan produk, dan Views/Tayangan video.
  - "viewer_*": Ambil dari bagian Penonton / Viewer Profile.
  - "cust_*": Ambil dari bagian Pembeli / Customer Profile.

Keluarkan HANYA objek JSON murni tanpa markdown atau teks tambahan:
{
  "pcu": "",
  "indirect_gmv": "",
  "direct_gmv": "",
  "total_order": "",
  "unit_sold": "",
  "views": "",
  "impressions": "",
  "product_clicks": "",
  "atc": "",
  "avd": "",
  "likes": "",
  "comments": "",
  "shares": "",
  "ads_cost": "",
  "overview_snapshots": [],
  "fyf_gmv": "", "fyf_imp": "", "fyf_views": "",
  "search_gmv": "", "search_imp": "", "search_views": "",
  "other_gmv": "", "other_imp": "", "other_views": "",
  "live_gmv": "", "live_imp": "", "live_views": "",
  "viewer_followers": "", "viewer_non_followers": "",
  "viewer_female": "", "viewer_male": "",
  "viewer_age_18_24": "", "viewer_age_25_34": "", "viewer_age_34_plus": "",
  "cust_followers": "", "cust_non_followers": "",
  "cust_female": "", "cust_male": "",
  "cust_age_18_24": "", "cust_age_25_34": "", "cust_age_34_plus": ""
}
"""

SHOPEE_EXTRACTION_PROMPT = """
Kamu adalah parser data dashboard Shopee Live Seller Center.
User mengunggah gabungan screenshot dari Shopee Live Dashboard ("Performa Livestream - Realtime", "Sumber Menonton Livestream", "Profil Penonton", "Profil Pembeli", dan opsional "Iklan Live").

ATURAN PEMETAAN KETAT (WAJIB DIPATUHI):
1. DARI SCREENSHOT "Performa Livestream - Realtime" DENGAN STATUS PESANAN = "Pesanan Siap Dikirim":
  - "direct_gmv": Ambil angka besar "Penjualan (Rp)" (misal "966.480.871").
  - "total_order": Ambil angka "Pesanan" (misal "642").
  - "unit_sold": Ambil angka "Produk Terjual" (misal "658").

2. DARI SCREENSHOT "Performa Livestream - Realtime" DENGAN STATUS PESANAN = "Pesanan Dibuat":
  - "indirect_gmv": Ambil angka besar "Penjualan (Rp)" (misal "1.639.707.828").
  - "views": Ambil angka "Dilihat" (misal "23.028").
  - "pcu": Ambil angka "Penonton Tertinggi" (misal "274").
  - "avd": Ambil "Durasi Rata-Rata Menonton" persis seperti tertulis (misal "00:04:18").
  - "likes": Ambil angka "Likes" di kanan bawah (misal "1.820").
  - "comments": Ambil angka total "Komentar" di panel oranye bawah (misal "2.569", ABAIKAN kotak "Komentar 1 menit terakhir").
  - "shares": Ambil angka "Shares" di kanan bawah (misal "10").
  - "shopee_ctr_pct": Ambil angka "Persentase Klik" tanpa tanda % (misal "109,4").

3. SNAPSHOT OVERVIEW PER SHIFT ("overview_snapshots"):
  - Jika ada beberapa screenshot "Pesanan Siap Dikirim" untuk checkpoint shift, ekstrak {"gmv": "<Penjualan Rp>", "views": "<Dilihat>"} untuk masing-masing screenshot ke list "overview_snapshots".

4. DARI SCREENSHOT "Sumber Menonton Livestream":
  - "sh_traf_toko": Persentase "Toko"
  - "sh_traf_live": Persentase "Tab Live & Video"
  - "sh_traf_beranda": Persentase "Beranda"
  - "sh_traf_riwayat": Persentase "Riwayat Pesanan Pembeli"
  - "sh_traf_rekomendasi": Persentase "Rekomendasi"
  - "sh_traf_lainnya": Persentase "Lainnya"

5. DARI SCREENSHOT "Profil Penonton" & "Profil Pembeli":
  - "sh_viewer_pengikut", "sh_viewer_non_pengikut", "sh_viewer_laki", "sh_viewer_perempuan", "sh_viewer_unknown" (isi "0" jika Tidak Diketahui tidak muncul).
  - "sh_cust_pengikut", "sh_cust_non_pengikut", "sh_cust_laki", "sh_cust_perempuan", "sh_cust_unknown" (isi "0" jika Tidak Diketahui tidak muncul).

6. DARI SCREENSHOT "Iklan Live" (JIKA ADA):
  - "ads_cost": Biaya / pengeluaran iklan live.
  - "shopee_roas_dash": Angka ROAS dashboard iklan live tanpa huruf x.

Keluarkan HANYA objek JSON murni tanpa markdown atau teks tambahan:
{
  "direct_gmv": "",
  "indirect_gmv": "",
  "total_order": "",
  "unit_sold": "",
  "views": "",
  "pcu": "",
  "avd": "",
  "likes": "",
  "comments": "",
  "shares": "",
  "shopee_ctr_pct": "",
  "ads_cost": "",
  "shopee_roas_dash": "",
  "overview_snapshots": [],
  "sh_traf_toko": "",
  "sh_traf_live": "",
  "sh_traf_beranda": "",
  "sh_traf_riwayat": "",
  "sh_traf_rekomendasi": "",
  "sh_traf_lainnya": "",
  "sh_viewer_pengikut": "",
  "sh_viewer_non_pengikut": "",
  "sh_viewer_laki": "",
  "sh_viewer_perempuan": "",
  "sh_viewer_unknown": "",
  "sh_cust_pengikut": "",
  "sh_cust_non_pengikut": "",
  "sh_cust_laki": "",
  "sh_cust_perempuan": "",
  "sh_cust_unknown": ""
}
"""


def encode_image_b64(uploaded_file) -> str:
    img = Image.open(uploaded_file).convert("RGB")
    max_dim = 1600
    if max(img.size) > max_dim:
        img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def merge_extracted_dicts(base: dict, incoming: dict) -> dict:
    for k, v in incoming.items():
        if k == "overview_snapshots":
            if isinstance(v, list):
                base.setdefault("overview_snapshots", []).extend(v)
        elif v is not None and str(v).strip() != "":
            if k in ("indirect_gmv", "direct_gmv", "views"):
                if parse_num(v) >= parse_num(base.get(k, "")):
                    base[k] = str(v).strip()
            elif not base.get(k):
                base[k] = str(v).strip()
    return base


def get_live_openrouter_vision_models(client: OpenAI) -> list[str]:
    try:
        models_resp = client.models.list()
        vision_free = []
        for m in models_resp.data:
            mid = getattr(m, "id", "")
            if not mid.endswith(":free") or mid == "openrouter/free":
                continue
            raw_m = m.model_dump() if hasattr(m, "model_dump") else {}
            arch = raw_m.get("architecture") or {}
            input_mods = arch.get("input_modalities") or []
            modality_str = str(arch.get("modality", "")).lower()
            if "image" in input_mods or "image" in modality_str:
                vision_free.append(mid)

        # Prioritaskan model ukuran besar/kuat terlebih dahulu jika tersedia
        priority_keywords = ("gemini", "qwen", "gemma", "mistral", "llama", "nemotron")
        vision_free.sort(
            key=lambda x: next(
                (i for i, kw in enumerate(priority_keywords) if kw in x.lower()),
                len(priority_keywords),
            )
        )
        if vision_free:
            return vision_free
    except Exception:
        pass

    return [
        "google/gemma-3-27b-it:free",
        "mistralai/mistral-small-3.1-24b-instruct:free",
        "nvidia/nemotron-nano-12b-v2-vl:free",
        "qwen/qwen2.5-vl-72b-instruct:free",
    ]


def extract_from_images(api_key: str, uploaded_files: list, platform: str) -> dict:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    prompt = SHOPEE_EXTRACTION_PROMPT if platform == "Shopee" else TIKTOK_EXTRACTION_PROMPT
    free_vision_models = get_live_openrouter_vision_models(client)

    merged_result = {"overview_snapshots": []}
    errors_log = []

    for f in uploaded_files:
        f.seek(0)
        b64 = encode_image_b64(f)
        content_parts = [
            {"type": "text", "text": prompt},
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
            },
        ]

        img_done = False
        for model_name in free_vision_models:
            for _ in range(2):
                try:
                    response = client.chat.completions.create(
                        model=model_name,
                        messages=[{"role": "user", "content": content_parts}],
                        temperature=0.0,
                        max_tokens=2048,
                    )
                    if not response.choices or not response.choices[0].message:
                        errors_log.append(f"{model_name}: respons kosong")
                        break
                    msg_content = response.choices[0].message.content
                    if not msg_content or not str(msg_content).strip():
                        errors_log.append(f"{model_name}: teks kosong")
                        break

                    raw_text = str(msg_content).strip()
                    raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
                    raw_text = re.sub(r"\s*```$", "", raw_text)
                    match_json = re.search(r"\{.*\}", raw_text, flags=re.DOTALL)
                    if not match_json:
                        errors_log.append(f"{model_name}: bukan JSON")
                        break

                    parsed_single = json.loads(match_json.group(0))
                    merged_result = merge_extracted_dicts(merged_result, parsed_single)
                    img_done = True
                    break
                except Exception as e:
                    err_msg = str(e)
                    errors_log.append(f"{model_name}: {err_msg[:120]}")
                    err_str = err_msg.lower()
                    if "429" in err_str or "503" in err_str or "rate" in err_str:
                        time.sleep(3)
                        continue
                    break
            if img_done:
                break

        if not img_done:
            detail = " | ".join(errors_log[-3:]) if errors_log else "Tidak ada model vision gratis yang merespons."
            raise RuntimeError(f"Semua model vision gratis sedang sibuk/gagal ({detail})")

    return merged_result


# ==========================================
# AUTO-DRAFT NARASI OPERASIONAL
# ==========================================

def generate_narratives(m: dict) -> tuple[str, str, str, str]:
    platform = m["platform"]
    views = m["views"]
    ctr = m["ctr"]
    comments = m["comments"]
    avd = m["avd"]
    orders = m["total_order"]
    cvr = m["cvr"]
    indirect = m["indirect_gmv"]
    direct = m["direct_gmv"]
    roas = m["roas"]

    if platform == "Shopee":
        sum_line_1 = (
            f"- Sesi Shopee Live mencatat {fmt_int(views)} views dengan persentase klik (CTR) {ctr:.2f}%, "
            f"{fmt_int(comments)} komentar, dan rata-rata durasi tonton (AVD) {avd}."
        )
        sum_line_2 = (
            f"- Tercatat {fmt_int(orders)} pesanan siap dikirim (CVR {cvr:.2f}%) dengan "
            f"Direct GMV Rp {fmt_rp(direct)} (Pesanan Siap Dikirim) dan Indirect GMV Rp {fmt_rp(indirect)} (Pesanan Dibuat)."
        )
    else:
        imp = m["impressions"]
        clicks = m["product_clicks"]
        sum_line_1 = (
            f"- Sesi live mencatat {fmt_int(views)} views dari {fmt_int(imp)} impressions "
            f"dengan CTR {ctr:.2f}% ({fmt_int(clicks)} klik produk), {fmt_int(comments)} komentar, "
            f"dan rata-rata durasi tonton (AVD) {avd}."
        )
        if indirect >= direct:
            gmv_note = (
                f"Indirect GMV (Rp {fmt_rp(indirect)}) lebih dominan dibanding Direct GMV (Rp {fmt_rp(direct)}), "
                f"menunjukkan banyak audiens menyimpan produk ke keranjang terlebih dahulu dan menyelesaikan checkout setelah sesi berjalan."
            )
        else:
            gmv_note = (
                f"Direct GMV (Rp {fmt_rp(direct)}) mendominasi perolehan sesi dibanding Indirect GMV (Rp {fmt_rp(indirect)}), "
                f"menandakan audiens langsung merespons penawaran etalase saat live berlangsung."
            )
        sum_line_2 = f"- Tercatat {fmt_int(orders)} order dengan CVR {cvr:.2f}%. {gmv_note}"

    summary_text = f"{sum_line_1}\n{sum_line_2}"

    issues = []
    if ctr >= 3.0 and cvr < 1.5:
        issues.append("- Minat klik etalase sudah tinggi, namun konversi ke pembayaran masih tertahan karena audiens membandingkan harga dan menunggu promo.")
    elif ctr < 3.0:
        issues.append("- CTR etalase masih perlu didorong agar lebih banyak penonton tertarik membuka keranjang produk.")
    else:
        issues.append("- Trafik penonton sempat melandai di jam transisi antar-shift sehingga momentum interaksi chat perlu dijaga lebih konsisten.")
    issues.append("- Sebagian audiens masih menunda penyelesaian pembayaran setelah memasukkan produk ke keranjang.")

    actions = [
        "- Perkuat call-to-action dan urgency klaim voucher serta batas waktu promo setiap 10-15 menit untuk mempercepat keputusan checkout.",
        "- Tampilkan perbandingan ukuran, kompartemen, dan detail fisik produk unggulan secara berkala saat trafik masuk meningkat."
    ]

    if roas > 0:
        insights = [
            f"- Dukungan iklan menghasilkan ROAS {roas:.2f}x dan membantu menjaga visibilitas produk utama di etalase selama sesi berlangsung."
        ]
    else:
        insights = [
            "- Audiens menunjukkan ketertarikan tinggi pada SKU utama yang sering didemokan langsung oleh host di depan kamera."
        ]

    return summary_text, "\n".join(issues), "\n".join(actions), "\n".join(insights)


# ==========================================
# STATE INITIALIZATION
# ==========================================

MODE_OPTIONS = [
    "Mulai dari Awal Live (0)",
    "Masuk Siang / Lanjut Sesi (Hitung Selisih)",
]

DEFAULTS = {
    "platform": "TikTok",
    "num_shifts": 2,
    "jam_sesi": "13.00-18.00",
    "auto_sync_jam": True,
    "operator": "Arman",
    "mode_sesi": MODE_OPTIONS[0],
    "baseline_gmv": "",
    "baseline_views": "",
    "indirect_gmv": "",
    "direct_gmv": "",
    "total_order": "",
    "unit_sold": "",
    "views": "",
    "pcu": "",
    "impressions": "",
    "product_clicks": "",
    "atc": "",
    "avd": "0s",
    "likes": "",
    "comments": "",
    "shares": "",
    "ads_cost": "",
    "shopee_ctr_pct": "",
    "shopee_roas_dash": "",
    "raw_product_paste": "",
    "prod_parse_msg": "",
    "prod_parse_err": "",
    "top_clicked": "",
    "sh_top_clicked_1": "",
    "sh_top_clicked_2": "",
    "sh_top_clicked_3": "",
    "sh_top_clicked_4": "",
    "sh_top_clicked_5": "",
    "top_sold_1_name": "", "top_sold_1_qty": "",
    "top_sold_2_name": "", "top_sold_2_qty": "",
    "top_sold_3_name": "", "top_sold_3_qty": "",
    "top_gmv_1_name": "", "top_gmv_1_val": "", "top_gmv_1_qty": "",
    "top_gmv_2_name": "", "top_gmv_2_val": "", "top_gmv_2_qty": "",
    "top_gmv_3_name": "", "top_gmv_3_val": "", "top_gmv_3_qty": "",
    "fyf_gmv": "", "fyf_imp": "", "fyf_views": "",
    "search_gmv": "", "search_imp": "", "search_views": "",
    "other_gmv": "", "other_imp": "", "other_views": "",
    "live_gmv": "", "live_imp": "", "live_views": "",
    "traffic_note": "",
    "viewer_followers": "", "viewer_non_followers": "",
    "viewer_female": "", "viewer_male": "",
    "viewer_age_18_24": "", "viewer_age_25_34": "", "viewer_age_34_plus": "",
    "cust_followers": "", "cust_non_followers": "",
    "cust_female": "", "cust_male": "",
    "cust_age_18_24": "", "cust_age_25_34": "", "cust_age_34_plus": "",
    "sh_traf_toko": "",
    "sh_traf_live": "",
    "sh_traf_beranda": "",
    "sh_traf_riwayat": "",
    "sh_traf_rekomendasi": "",
    "sh_traf_lainnya": "",
    "sh_viewer_pengikut": "",
    "sh_viewer_non_pengikut": "",
    "sh_viewer_laki": "",
    "sh_viewer_perempuan": "",
    "sh_viewer_unknown": "",
    "sh_cust_pengikut": "",
    "sh_cust_non_pengikut": "",
    "sh_cust_laki": "",
    "sh_cust_perempuan": "",
    "sh_cust_unknown": "",
    "summary_text": "",
    "issue_text": "",
    "action_text": "",
    "insight_text": "",
    "extract_msg": "",
}

for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

DEFAULT_SHIFT_HOURS = {
    1: "13.00-15.00",
    2: "15.00-18.00",
    3: "18.00-21.00",
    4: "21.00-00.00",
    5: "00.00-03.00",
}

for s_idx in range(1, 6):
    st.session_state.setdefault(f"s{s_idx}_host", "")
    st.session_state.setdefault(f"s{s_idx}_jam", DEFAULT_SHIFT_HOURS[s_idx])
    st.session_state.setdefault(f"s{s_idx}_gmv", "")
    st.session_state.setdefault(f"s{s_idx}_views", "")
    st.session_state.setdefault(f"s{s_idx}_req", "- \n- ")
    for c_idx in range(1, 7):
        st.session_state.setdefault(f"s{s_idx}_skor_{c_idx}", 4.3)
        st.session_state.setdefault(f"s{s_idx}_cat_{c_idx}", "")


# ==========================================
# SIDEBAR: API KEY (SECRETS / MANUAL) & PANDUAN
# ==========================================

secret_api_key = get_secret_safe("OPENROUTER_API_KEY") or get_secret_safe("GEMINI_API_KEY")

with st.sidebar:
    st.markdown("### Pengaturan Auto-Extract")
    if secret_api_key:
        api_key = secret_api_key
        st.success("OpenRouter Vision API Key aktif dari Brankas Secrets.")
    else:
        api_key = st.text_input(
            "OpenRouter API Key (sk-or-v1-...)",
            type="password",
            help="Isi jika belum disimpan di st.secrets.",
        )

    st.caption(
        "Tabel produk di Bagian 4 berjalan 100% lokal tanpa API key."
    )
    st.divider()
    st.markdown("### Ringkasan Mapping Data")
    st.markdown(
        "**TikTok:**\n"
        "- `PCU`: Hanya dari *Peak concurrent viewers* (LIVE Center dark mode).\n"
        "- Metrik lain & persentase: Seller Center.\n\n"
        "**Shopee:**\n"
        "- `Pesanan Siap Dikirim` $\\rightarrow$ Direct GMV, Order, Unit Sold, GMV Shift.\n"
        "- `Pesanan Dibuat` $\\rightarrow$ Indirect GMV, Views, PCU, AVD, Likes, Comments, Shares, CTR."
    )

    if get_secret_safe("APP_PASSWORD"):
        st.divider()
        if st.button("Kunci / Logout"):
            st.session_state["authenticated"] = False
            st.rerun()


# ==========================================
# HERO BANNER & PLATFORM SWITCHER
# ==========================================

is_shopee = st.session_state["platform"] == "Shopee"
banner_cls = "hero-banner shopee-theme" if is_shopee else "hero-banner"
badge_txt = "Shopee Live Operations" if is_shopee else "TikTok Live Operations"

st.markdown(
    f"""
    <div class="{banner_cls}">
        <span class="hero-badge">{badge_txt}</span>
        <h1>Live Insight Report Builder ({st.session_state['platform']})</h1>
        <p>Ekstrak screenshot dashboard, auto-parse daftar produk, hitung selisih shift otomatis, dan salin laporan + baris Excel.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

plat_col1, plat_col2 = st.columns([2, 3])
with plat_col1:
    st.radio(
        "Pilih Platform Laporan",
        options=["TikTok", "Shopee"],
        key="platform",
        horizontal=True,
    )

is_shopee = st.session_state["platform"] == "Shopee"
allowed_shifts = [2, 3, 4, 5] if is_shopee else [2, 3]
if st.session_state["num_shifts"] not in allowed_shifts:
    st.session_state["num_shifts"] = 3 if is_shopee else 2

num_shifts = int(st.session_state["num_shifts"])

if st.session_state.get("auto_sync_jam", True):
    shift_jams_now = [st.session_state[f"s{i}_jam"] for i in range(1, num_shifts + 1)]
    st.session_state["jam_sesi"] = derive_overall_jam(shift_jams_now, st.session_state["jam_sesi"])


# ==========================================
# BLOK 1: AUTO-ISI DARI SCREENSHOT
# ==========================================

accent_1 = "#EE4D2D" if is_shopee else "#06B6D4"
section_badge("1", f"Auto-Isi dari Screenshot Dashboard {st.session_state['platform']} (Opsional)", accent_1)

upload_label = (
    "Pilih screenshot Shopee Live (Pesanan Siap Dikirim, Pesanan Dibuat, Sumber Menonton, Profil Penonton/Pembeli, Iklan Live)"
    if is_shopee
    else "Pilih screenshot TikTok (Overview Seller Center, PCU LIVE Center dark mode, Traffic Source, Demographics)"
)

with st.expander(f"Upload Screenshot Dashboard {st.session_state['platform']}", expanded=True):
    uploaded_imgs = st.file_uploader(
        upload_label,
        type=["png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
    )
    if st.button("Ekstrak Angka dari Screenshot", type="primary"):
        if not HAS_OPENAI:
            st.error("Library openai belum terpasang. Pastikan 'openai' ada di requirements.txt")
        elif not api_key:
            st.warning("Masukkan OpenRouter API Key (sk-or-v1-...) di sidebar kiri atau di Secrets.")
        elif not uploaded_imgs:
            st.warning("Pilih minimal 1 gambar screenshot dashboard terlebih dahulu.")
        else:
            with st.spinner("Membaca angka dari screenshot..."):
                try:
                    extracted = extract_from_images(api_key, uploaded_imgs, st.session_state["platform"])

                    for key, val in extracted.items():
                        if key == "overview_snapshots":
                            continue
                        if val is not None and str(val).strip() != "" and key in st.session_state:
                            st.session_state[key] = str(val).strip()

                    snaps = extracted.get("overview_snapshots") or []
                    valid_snaps = [
                        s for s in snaps
                        if isinstance(s, dict) and parse_num(s.get("gmv")) > 0
                    ]
                    valid_snaps.sort(key=lambda x: parse_num(x.get("gmv")))

                    unique_snaps = []
                    for sp in valid_snaps:
                        if not unique_snaps or abs(parse_num(sp.get("gmv")) - parse_num(unique_snaps[-1].get("gmv"))) > 1:
                            unique_snaps.append(sp)

                    if len(unique_snaps) >= 3:
                        st.session_state["mode_sesi"] = MODE_OPTIONS[1]
                        st.session_state["baseline_gmv"] = str(unique_snaps[0].get("gmv", "")).strip()
                        st.session_state["baseline_views"] = str(unique_snaps[0].get("views", "")).strip()
                        st.session_state["s1_gmv"] = str(unique_snaps[1].get("gmv", "")).strip()
                        st.session_state["s1_views"] = str(unique_snaps[1].get("views", "")).strip()
                        st.session_state["s2_gmv"] = str(unique_snaps[2].get("gmv", "")).strip()
                        st.session_state["s2_views"] = str(unique_snaps[2].get("views", "")).strip()
                    elif len(unique_snaps) == 2:
                        st.session_state["s1_gmv"] = str(unique_snaps[0].get("gmv", "")).strip()
                        st.session_state["s1_views"] = str(unique_snaps[0].get("views", "")).strip()
                        st.session_state["s2_gmv"] = str(unique_snaps[1].get("gmv", "")).strip()
                        st.session_state["s2_views"] = str(unique_snaps[1].get("views", "")).strip()

                    st.session_state["extract_msg"] = "Ekstraksi selesai! Cek kembali angka di bawah sebelum salin laporan."
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal memproses gambar: {e}")

    if st.session_state["extract_msg"]:
        st.success(st.session_state["extract_msg"])


# ==========================================
# BLOK 2: INFORMASI SESI & DASHBOARD OVERVIEW
# ==========================================

section_badge("2", "Informasi Sesi & Dashboard Overview (Angka Akhir Dashboard)", "#FE2C55")

c1, c2, c3, c4 = st.columns(4)
with c1:
    tgl_sesi = st.date_input("Tanggal Sesi", value=date.today())
with c2:
    st.text_input("Jam Sesi Keseluruhan", key="jam_sesi", placeholder="13.00-18.00")
    st.checkbox("Auto-sync jam sesi dari Shift 1 - Shift Akhir", key="auto_sync_jam")
with c3:
    st.text_input("Nama Operator", key="operator")
with c4:
    st.selectbox("Jumlah Shift Host", options=allowed_shifts, key="num_shifts")

if is_shopee:
    o1, o2, o3, o4 = st.columns(4)
    with o1:
        st.text_input("Indirect GMV (Pesanan Dibuat)", key="indirect_gmv", placeholder="1.639.707.828")
        st.text_input("Views / Dilihat (Pesanan Dibuat)", key="views", placeholder="23.028")
        st.text_input("Likes", key="likes", placeholder="1.820")
    with o2:
        st.text_input("Direct GMV (Pesanan Siap Dikirim)", key="direct_gmv", placeholder="966.480.871")
        st.text_input("PCU (Penonton Tertinggi)", key="pcu", placeholder="274")
        st.text_input("Comments (Total Komentar)", key="comments", placeholder="2.569")
    with o3:
        st.text_input("Total Order (Pesanan Siap Dikirim)", key="total_order", placeholder="642")
        st.text_input("CTR / Persentase Klik (%)", key="shopee_ctr_pct", placeholder="109,4")
        st.text_input("Shares", key="shares", placeholder="10")
    with o4:
        st.text_input("Unit Sold (Produk Terjual)", key="unit_sold", placeholder="658")
        st.text_input("AVD (Contoh: 00:04:18)", key="avd", placeholder="00:04:18")
        st.text_input("Ads Cost (Rp)", key="ads_cost", placeholder="500.000")
        st.text_input("ROAS Dashboard Iklan Live (x)", key="shopee_roas_dash", placeholder="12.5")
else:
    o1, o2, o3, o4 = st.columns(4)
    with o1:
        st.text_input("Indirect GMV (Attributed)", key="indirect_gmv", placeholder="34,532,924")
        st.text_input("Impressions", key="impressions", placeholder="186.13K")
        st.text_input("Likes", key="likes", placeholder="2,820")
        st.text_input("Ads Cost", key="ads_cost", placeholder="846.82K")
    with o2:
        st.text_input("Direct GMV (Est. GMV)", key="direct_gmv", placeholder="15.51M")
        st.text_input("Product Clicks", key="product_clicks", placeholder="2.02K")
        st.text_input("Comments", key="comments", placeholder="196")
    with o3:
        st.text_input("Total Order (Attributed)", key="total_order", placeholder="10")
        st.text_input("Total Add to Cart (ATC)", key="atc", placeholder="124")
        st.text_input("Shares", key="shares", placeholder="5")
    with o4:
        st.text_input("Unit Sold (Item Sold)", key="unit_sold", placeholder="11")
        st.text_input("Total Views (Seller Center)", key="views", placeholder="4,020")
        st.text_input("PCU (Peak Concurrent)", key="pcu", placeholder="38")
        st.text_input("AVD (Contoh: 43s)", key="avd", placeholder="43s")


# ==========================================
# BLOK 3: DATA PER SHIFT & EVALUASI HOST
# ==========================================

num_shifts = int(st.session_state["num_shifts"])
section_badge("3", f"Data Kumulatif per Shift & Evaluasi Host ({num_shifts} Shift)", "#8B5CF6")

st.radio(
    "Mode Mulai Sesi",
    options=MODE_OPTIONS,
    key="mode_sesi",
    horizontal=True,
)

is_masuk_siang = st.session_state["mode_sesi"] == MODE_OPTIONS[1]

if is_masuk_siang:
    st.info(
        "Mode Masuk Siang aktif: Masukkan angka GMV & Views dari screenshot terakhir sebelum shift lu dimulai "
        "(misal akhir shift host pagi). Selisih per shift, Total GMV/H, dan Total GPM otomatis dihitung setelah titik ini."
    )
    cp1, cp2 = st.columns(2)
    with cp1:
        st.text_input("GMV Akhir Checkpoint (Sebelum Shift 1)", key="baseline_gmv", placeholder="12,500,000")
    with cp2:
        st.text_input("Views Akhir Checkpoint (Sebelum Shift 1)", key="baseline_views", placeholder="1,850")
else:
    st.session_state["baseline_gmv"] = ""
    st.session_state["baseline_views"] = ""

KRITERIA_HINTS = [
    "Opening, energy & greeting",
    "Responsivitas chat & interaksi",
    "Product knowledge & demo fisik",
    "Urgency stok, promo & voucher",
    "Postur, grooming & framing kamera",
    "Koordinasi dengan operator & pacing"
]

shift_tabs = st.tabs([f"Shift {i}" for i in range(1, num_shifts + 1)])

for idx, tab in enumerate(shift_tabs, start=1):
    with tab:
        sc1, sc2, sc3, sc4 = st.columns(4)
        with sc1:
            st.text_input(f"Nama Host Shift {idx}", key=f"s{idx}_host", placeholder="Ketik nama host")
        with sc2:
            st.text_input(f"Jam Shift {idx}", key=f"s{idx}_jam", placeholder=DEFAULT_SHIFT_HOURS[idx])
        with sc3:
            gmv_hint = "GMV Siap Dikirim Akhir Shift" if is_shopee else "GMV Dashboard Akhir Shift"
            st.text_input(f"{gmv_hint} {idx}", key=f"s{idx}_gmv", placeholder="21,114,688")
        with sc4:
            st.text_input(f"Views Kumulatif Akhir Shift {idx}", key=f"s{idx}_views", placeholder="2,450")

        st.markdown("**Penilaian 6 Kriteria Host (Skala 1.0 - 5.0)**")
        for c_i in range(1, 7):
            k_col1, k_col2 = st.columns([1, 4])
            with k_col1:
                st.number_input(
                    f"Skor {c_i}",
                    min_value=1.0,
                    max_value=5.0,
                    step=0.1,
                    format="%.1f",
                    key=f"s{idx}_skor_{c_i}",
                )
            with k_col2:
                st.text_input(
                    f"Catatan {c_i} ({KRITERIA_HINTS[c_i - 1]})",
                    key=f"s{idx}_cat_{c_i}",
                )

        st.text_area(
            f"Request / Pertanyaan Audiens di Chat (Shift {idx})",
            key=f"s{idx}_req",
            height=80,
        )


# ==========================================
# BLOK 4: PRODUCT TRAFFIC, TRAFFIC SOURCE & DEMOGRAPHICS
# ==========================================

def handle_product_paste():
    raw_txt = st.session_state["raw_product_paste"]
    if st.session_state["platform"] == "Shopee":
        parsed_items = parse_shopee_product_text(raw_txt)
        if not parsed_items:
            st.session_state["prod_parse_msg"] = ""
            st.session_state["prod_parse_err"] = "Format tabel produk Shopee belum terbaca. Pastikan menyalin baris nama produk, harga (Rp...), dan baris metriknya."
            return

        st.session_state["prod_parse_err"] = ""

        by_clicks = sorted(parsed_items, key=lambda x: (x["clicks"], x["gmv"]), reverse=True)
        top_clicked_items = [it for it in by_clicks if it["clicks"] > 0][:5]
        for i in range(1, 6):
            if i <= len(top_clicked_items):
                it = top_clicked_items[i - 1]
                st.session_state[f"sh_top_clicked_{i}"] = f"{it['name']} ({fmt_int(it['clicks'])} klik)"
            else:
                st.session_state[f"sh_top_clicked_{i}"] = ""

        by_sold = sorted(parsed_items, key=lambda x: (x["sold"], x["gmv"], x["clicks"]), reverse=True)
        top_sold_items = [it for it in by_sold if it["sold"] > 0][:3]
        for i in range(1, 4):
            if i <= len(top_sold_items):
                st.session_state[f"top_sold_{i}_name"] = top_sold_items[i - 1]["name"]
                st.session_state[f"top_sold_{i}_qty"] = fmt_int(top_sold_items[i - 1]["sold"])
            else:
                st.session_state[f"top_sold_{i}_name"] = ""
                st.session_state[f"top_sold_{i}_qty"] = ""

        by_gmv = sorted(parsed_items, key=lambda x: (x["gmv"], x["sold"], x["clicks"]), reverse=True)
        top_gmv_items = [it for it in by_gmv if it["gmv"] > 0][:3]
        for i in range(1, 4):
            if i <= len(top_gmv_items):
                st.session_state[f"top_gmv_{i}_name"] = top_gmv_items[i - 1]["name"]
                st.session_state[f"top_gmv_{i}_val"] = fmt_rp(top_gmv_items[i - 1]["gmv"])
                st.session_state[f"top_gmv_{i}_qty"] = fmt_int(top_gmv_items[i - 1]["sold"])
            else:
                st.session_state[f"top_gmv_{i}_name"] = ""
                st.session_state[f"top_gmv_{i}_val"] = ""
                st.session_state[f"top_gmv_{i}_qty"] = ""

        st.session_state["prod_parse_msg"] = (
            f"Berhasil memproses {len(parsed_items)} produk unik Shopee! Top 5 Clicked, Top 3 Terjual, dan Top 3 Nilai Penjualan otomatis terisi."
        )
    else:
        parsed_items = parse_tiktok_product_text(raw_txt)
        if not parsed_items:
            st.session_state["prod_parse_msg"] = ""
            st.session_state["prod_parse_err"] = "Format tabel produk TikTok belum terbaca. Pastikan ikut menyalin baris nama produk hingga angka-angkanya."
            return

        st.session_state["prod_parse_err"] = ""

        by_clicks = sorted(parsed_items, key=lambda x: (x["clicks"], x["imp"]), reverse=True)
        top_clicked_items = [it for it in by_clicks if it["clicks"] > 0][:3]
        st.session_state["top_clicked"] = ", ".join(
            f"{it['name']} ({fmt_int(it['clicks'])} klik)" for it in top_clicked_items
        )

        by_sold = sorted(parsed_items, key=lambda x: (x["sold"], x["gmv"], x["clicks"]), reverse=True)
        top_sold_items = [it for it in by_sold if it["sold"] > 0][:3]
        for i in range(1, 4):
            if i <= len(top_sold_items):
                st.session_state[f"top_sold_{i}_name"] = top_sold_items[i - 1]["name"]
                st.session_state[f"top_sold_{i}_qty"] = fmt_int(top_sold_items[i - 1]["sold"])
            else:
                st.session_state[f"top_sold_{i}_name"] = ""
                st.session_state[f"top_sold_{i}_qty"] = ""

        by_gmv = sorted(parsed_items, key=lambda x: (x["gmv"], x["sold"], x["clicks"]), reverse=True)
        top_gmv_items = [it for it in by_gmv if it["gmv"] > 0][:3]
        for i in range(1, 4):
            if i <= len(top_gmv_items):
                st.session_state[f"top_gmv_{i}_name"] = top_gmv_items[i - 1]["name"]
                st.session_state[f"top_gmv_{i}_val"] = fmt_rp(top_gmv_items[i - 1]["gmv"])
                st.session_state[f"top_gmv_{i}_qty"] = fmt_int(top_gmv_items[i - 1]["sold"])
            else:
                st.session_state[f"top_gmv_{i}_name"] = ""
                st.session_state[f"top_gmv_{i}_val"] = ""
                st.session_state[f"top_gmv_{i}_qty"] = ""

        total_table_atc = sum(it["atc"] for it in parsed_items)
        atc_note = ""
        if not st.session_state["atc"].strip() and total_table_atc > 0:
            st.session_state["atc"] = fmt_int(total_table_atc)
            atc_note = f" | Total ATC ({fmt_int(total_table_atc)}) juga otomatis diisikan ke Bagian 2."

        st.session_state["prod_parse_msg"] = (
            f"Berhasil memproses {len(parsed_items)} produk TikTok! Top Clicked, Produk Terjual, dan Nilai Penjualan otomatis terisi{atc_note}"
        )


section_badge("4", "Produk, Traffic Source & Demografi", "#F59E0B")
tab_prod, tab_traf, tab_demo = st.tabs(["Product Traffic", "Traffic Source", "Viewer & Customer Profile"])

with tab_prod:
    if is_shopee:
        st.markdown("**Multi-Paste Tabel Produk Shopee (Sort Klik Page 1 + Sort Penjualan Page 1)**")
        st.text_area(
            "Paste hasil blok Page 1 (urut Klik) dan Page 1 (urut Penjualan) sekaligus di sini—duplikat otomatis digabung:",
            key="raw_product_paste",
            height=120,
            placeholder="Samsonite Koper Hardcase Straren...\nRp2.795.000\n87\t3,6%\t0\t0\tRp0",
        )
    else:
        st.markdown("**Auto-Isi dari Paste Tabel Produk TikTok Seller Center**")
        st.text_area(
            "Blok daftar produk dari halaman Product List TikTok Seller Center lalu Ctrl+V di sini:",
            key="raw_product_paste",
            height=120,
            placeholder="1\nSamsonite Koper Hardcase Volant...\nID: 1738510653651715644\nPinned\nRp0...",
        )

    st.button("Proses & Isi Otomatis Data Produk", type="primary", on_click=handle_product_paste)

    if st.session_state["prod_parse_err"]:
        st.warning(st.session_state["prod_parse_err"])
    if st.session_state["prod_parse_msg"]:
        st.success(st.session_state["prod_parse_msg"])

    st.divider()
    if is_shopee:
        st.markdown("**Top 5 Clicked Products (Shopee)**")
        for i in range(1, 6):
            st.text_input(
                f"Top Clicked #{i}",
                key=f"sh_top_clicked_{i}",
                placeholder="American Tourister Curio Spinner 68cm (120 klik)",
            )
    else:
        st.text_input(
            "Top Clicked Products (TikTok)",
            key="top_clicked",
            placeholder="Samsonite Volant Spinner 68cm (95 klik), ...",
        )

    p_left, p_right = st.columns(2)
    with p_left:
        st.markdown("**Produk dengan Jumlah Terjual Tertinggi (Top 3)**")
        for i in range(1, 4):
            pc1, pc2 = st.columns([3, 1])
            with pc1:
                st.text_input(f"Nama Produk Terjual #{i}", key=f"top_sold_{i}_name")
            with pc2:
                st.text_input(f"Qty #{i}", key=f"top_sold_{i}_qty", placeholder="1")
    with p_right:
        st.markdown("**Produk dengan Nilai Penjualan Tertinggi (Top 3)**")
        for i in range(1, 4):
            if is_shopee:
                pg1, pg2 = st.columns([3, 2])
                with pg1:
                    st.text_input(f"Nama Produk GMV #{i}", key=f"top_gmv_{i}_name")
                with pg2:
                    st.text_input(f"GMV #{i} (Rp)", key=f"top_gmv_{i}_val", placeholder="4.614.800")
            else:
                pg1, pg2, pg3 = st.columns([3, 2, 1])
                with pg1:
                    st.text_input(f"Nama Produk GMV #{i}", key=f"top_gmv_{i}_name")
                with pg2:
                    st.text_input(f"GMV #{i} (Rp)", key=f"top_gmv_{i}_val", placeholder="4.614.800")
                with pg3:
                    st.text_input(f"Terjual #{i}", key=f"top_gmv_{i}_qty", placeholder="1")

with tab_traf:
    if is_shopee:
        st.markdown("**Sumber Menonton Livestream Shopee (%)**")
        st1, st2, st3 = st.columns(3)
        with st1:
            st.text_input("Toko (%)", key="sh_traf_toko", placeholder="12.9")
            st.text_input("Tab Live & Video (%)", key="sh_traf_live", placeholder="29.3")
        with st2:
            st.text_input("Beranda (%)", key="sh_traf_beranda", placeholder="29.8")
            st.text_input("Riwayat Pesanan Pembeli (%)", key="sh_traf_riwayat", placeholder="3.2")
        with st3:
            st.text_input("Rekomendasi (%)", key="sh_traf_rekomendasi", placeholder="5.0")
            st.text_input("Lainnya (%)", key="sh_traf_lainnya", placeholder="19.7")
    else:
        t1, t2, t3, t4 = st.columns(4)
        with t1:
            st.markdown("**For You Feed**")
            st.text_input("FYF GMV (%)", key="fyf_gmv", placeholder="51.67")
            st.text_input("FYF Impressions (%)", key="fyf_imp", placeholder="91.12")
            st.text_input("FYF Views (%)", key="fyf_views", placeholder="74.7")
        with t2:
            st.markdown("**Search**")
            st.text_input("Search GMV (%)", key="search_gmv", placeholder="0")
            st.text_input("Search Impressions (%)", key="search_imp", placeholder="0")
            st.text_input("Search Views (%)", key="search_views", placeholder="0")
        with t3:
            st.markdown("**Other Channels**")
            st.text_input("Other GMV (%)", key="other_gmv", placeholder="0")
            st.text_input("Other Impressions (%)", key="other_imp", placeholder="0")
            st.text_input("Other Views (%)", key="other_views", placeholder="0")
        with t4:
            st.markdown("**Live Feed**")
            st.text_input("Live Feed GMV (%)", key="live_gmv", placeholder="0")
            st.text_input("Live Feed Impressions (%)", key="live_imp", placeholder="0")
            st.text_input("Live Feed Views (%)", key="live_views", placeholder="0")
        st.text_input("Note Traffic Source (Opsional)", key="traffic_note")

with tab_demo:
    if is_shopee:
        d_left, d_right = st.columns(2)
        with d_left:
            st.markdown("**Viewer Profile (%)**")
            st.text_input("Pengikut (%)", key="sh_viewer_pengikut", placeholder="20")
            st.text_input("Non-Pengikut (%)", key="sh_viewer_non_pengikut", placeholder="80")
            st.text_input("Laki-laki (%)", key="sh_viewer_laki", placeholder="23.8")
            st.text_input("Perempuan (%)", key="sh_viewer_perempuan", placeholder="75.9")
            st.text_input("Tidak Diketahui (%)", key="sh_viewer_unknown", placeholder="0.3")
        with d_right:
            st.markdown("**Customer Profile (%)**")
            st.text_input("Pengikut (%)", key="sh_cust_pengikut", placeholder="33.3")
            st.text_input("Non-Pengikut (%)", key="sh_cust_non_pengikut", placeholder="66.7")
            st.text_input("Laki-laki (%)", key="sh_cust_laki", placeholder="21.1")
            st.text_input("Perempuan (%)", key="sh_cust_perempuan", placeholder="78.9")
            st.text_input("Tidak Diketahui (%)", key="sh_cust_unknown", placeholder="0")
    else:
        d_left, d_right = st.columns(2)
        with d_left:
            st.markdown("**Viewer Profile (%)**")
            st.text_input("Viewer Followers (%)", key="viewer_followers", placeholder="12")
            st.text_input("Viewer Non-followers (%)", key="viewer_non_followers", placeholder="88")
            st.text_input("Viewer Female (%)", key="viewer_female", placeholder="54")
            st.text_input("Viewer Male (%)", key="viewer_male", placeholder="46")
            st.text_input("Viewer 18-24 tahun (%)", key="viewer_age_18_24", placeholder="22")
            st.text_input("Viewer 25-34 tahun (%)", key="viewer_age_25_34", placeholder="48")
            st.text_input("Viewer >34 tahun (%)", key="viewer_age_34_plus", placeholder="30")
        with d_right:
            st.markdown("**Customer Profile (%)**")
            st.text_input("Customer Followers (%)", key="cust_followers", placeholder="25")
            st.text_input("Customer Non-followers (%)", key="cust_non_followers", placeholder="75")
            st.text_input("Customer Female (%)", key="cust_female", placeholder="60")
            st.text_input("Customer Male (%)", key="cust_male", placeholder="40")
            st.text_input("Customer 18-24 tahun (%)", key="cust_age_18_24", placeholder="15")
            st.text_input("Customer 25-34 tahun (%)", key="cust_age_25_34", placeholder="55")
            st.text_input("Customer >34 tahun (%)", key="cust_age_34_plus", placeholder="30")


# ==========================================
# KALKULASI METRIK, AUTO-SYNC OVERVIEW & LAPORAN
# ==========================================

base_gmv = parse_num(st.session_state["baseline_gmv"]) if is_masuk_siang else 0.0
base_views = parse_num(st.session_state["baseline_views"]) if is_masuk_siang else 0.0

shifts_data = []
prev_gmv = base_gmv
prev_views = base_views
total_hours = 0.0

for idx in range(1, num_shifts + 1):
    h_name = st.session_state[f"s{idx}_host"].strip() or f"Host Shift {idx}"
    h_jam = st.session_state[f"s{idx}_jam"].strip() or DEFAULT_SHIFT_HOURS[idx]
    durasi = parse_shift_hours(h_jam)
    total_hours += durasi

    cum_gmv = parse_num(st.session_state[f"s{idx}_gmv"])
    cum_views = parse_num(st.session_state[f"s{idx}_views"])

    net_gmv = max(0.0, cum_gmv - prev_gmv) if cum_gmv > 0 else 0.0
    net_views = max(0.0, cum_views - prev_views) if cum_views > 0 else 0.0

    if cum_gmv > 0:
        prev_gmv = cum_gmv
    if cum_views > 0:
        prev_views = cum_views

    gmv_per_h = (net_gmv / durasi) if durasi > 0 else 0.0
    gpm = (net_gmv / net_views * 1000.0) if net_views > 0 else 0.0

    scores = [float(st.session_state[f"s{idx}_skor_{c}"]) for c in range(1, 7)]
    notes = [st.session_state[f"s{idx}_cat_{c}"].strip() for c in range(1, 7)]
    avg_score = sum(scores) / len(scores)

    shifts_data.append({
        "idx": idx,
        "host": h_name,
        "jam": h_jam,
        "durasi": durasi,
        "cum_gmv": cum_gmv,
        "net_gmv": net_gmv,
        "net_views": net_views,
        "gmv_per_h": gmv_per_h,
        "gpm": gpm,
        "scores": scores,
        "notes": notes,
        "avg_score": avg_score,
        "kategori": kategori_skor(avg_score),
        "req": st.session_state[f"s{idx}_req"].strip(),
    })

indirect_gmv = parse_num(st.session_state["indirect_gmv"])
direct_gmv = parse_num(st.session_state["direct_gmv"])
views = parse_num(st.session_state["views"])

if prev_gmv > 0:
    if is_shopee and direct_gmv == 0:
        direct_gmv = prev_gmv
    elif not is_shopee and indirect_gmv == 0:
        indirect_gmv = prev_gmv

if prev_views > 0 and views == 0:
    views = prev_views

total_order = parse_num(st.session_state["total_order"])
unit_sold = parse_num(st.session_state["unit_sold"])
pcu = parse_num(st.session_state["pcu"])
impressions = parse_num(st.session_state["impressions"])
product_clicks = parse_num(st.session_state["product_clicks"])
atc = parse_num(st.session_state["atc"])
likes = parse_num(st.session_state["likes"])
comments = parse_num(st.session_state["comments"])
shares = parse_num(st.session_state["shares"])
ads_cost = parse_num(st.session_state["ads_cost"])
avd_str = st.session_state["avd"].strip() or ("00:00:00" if is_shopee else "0s")

default_ref_gmv = direct_gmv if is_shopee else indirect_gmv
session_gmv = (prev_gmv - base_gmv) if prev_gmv > base_gmv else max(0.0, default_ref_gmv - base_gmv)
session_views = (prev_views - base_views) if prev_views > base_views else max(0.0, views - base_views)
overview_views = views if views > 0 else session_views

er = ((likes + comments + shares) / overview_views * 100.0) if overview_views > 0 else 0.0
if is_shopee:
    ctr = parse_num(st.session_state["shopee_ctr_pct"], is_percentage=True)
else:
    ctr = (product_clicks / impressions * 100.0) if impressions > 0 else 0.0

atc_rate = (atc / overview_views * 100.0) if overview_views > 0 else 0.0
cvr = (total_order / overview_views * 100.0) if overview_views > 0 else 0.0
attr_est_ratio = (indirect_gmv / direct_gmv * 100.0) if direct_gmv > 0 else 0.0
roas = (direct_gmv / ads_cost) if ads_cost > 0 else 0.0

total_gmv_per_h = (session_gmv / total_hours) if total_hours > 0 else 0.0
total_gpm = (session_gmv / session_views * 1000.0) if session_views > 0 else 0.0


def handle_generate_narrative():
    s_txt, i_txt, a_txt, ins_txt = generate_narratives({
        "platform": st.session_state["platform"],
        "views": overview_views,
        "impressions": impressions,
        "ctr": ctr,
        "product_clicks": product_clicks,
        "comments": comments,
        "avd": avd_str,
        "total_order": total_order,
        "cvr": cvr,
        "indirect_gmv": indirect_gmv,
        "direct_gmv": direct_gmv,
        "roas": roas,
    })
    st.session_state["summary_text"] = s_txt
    st.session_state["issue_text"] = i_txt
    st.session_state["action_text"] = a_txt
    st.session_state["insight_text"] = ins_txt


section_badge("5", "Summary Analytic, Issue, Action Plan & Insight", "#10B981")
st.button("Generate Draf Narasi Otomatis dari Angka", on_click=handle_generate_narrative)

n1, n2 = st.columns(2)
with n1:
    st.text_area("Summary Analytic & Rootcause", key="summary_text", height=120)
    st.text_area("Issue", key="issue_text", height=100)
with n2:
    st.text_area("Action Plan", key="action_text", height=120)
    st.text_area("Insight", key="insight_text", height=100)


# ==========================================
# SUSUN TEKS FINAL SESUAI PLATFORM
# ==========================================

host_eval_blocks = []
for sd in shifts_data:
    lines = [f"{sd['host']} ({sd['jam']})"]
    for sc, nt in zip(sd["scores"], sd["notes"]):
        lines.append(f"Skor: {sc:.1f} / 5.0 | Catatan: {nt}")
    lines.append("")
    lines.append(f"Rata-rata Skor: {sd['avg_score']:.2f} / 5.0 | Kategori: {sd['kategori']}")
    host_eval_blocks.append("\n".join(lines))
host_eval_str = "\n_______________________________________\n".join(host_eval_blocks)

req_blocks = []
for sd in shifts_data:
    req_body = sd["req"] if sd["req"] else "- "
    req_blocks.append(f"{sd['host']} ({sd['jam']})\n{req_body}")
req_str = "\n________________\n".join(req_blocks)

gmvh_blocks = []
for sd in shifts_data:
    if is_shopee:
        gmvh_blocks.append(
            f"{sd['host']} ({sd['jam']})\n"
            f"GMV Dashboard: Rp {fmt_rp(sd['cum_gmv'])}\n"
            f"Selisih: Rp {fmt_rp(sd['net_gmv'])}\n"
            f"GMV/H: Rp {fmt_rp(sd['gmv_per_h'])}"
        )
    else:
        if sd["idx"] == 1 and not is_masuk_siang:
            gmvh_blocks.append(
                f"{sd['host']} ({sd['jam']})\n"
                f"GMV Dashboard: Rp {fmt_rp(sd['cum_gmv'])}\n\n"
                f"GMV/H: Rp {fmt_rp(sd['gmv_per_h'])}"
            )
        else:
            gmvh_blocks.append(
                f"{sd['host']}\n"
                f"GMV Dashboard: Rp {fmt_rp(sd['cum_gmv'])}\n"
                f"Selisih: Rp {fmt_rp(sd['net_gmv'])}\n"
                f"GMV/H: Rp {fmt_rp(sd['gmv_per_h'])}"
            )
gmvh_str = "\n____________________\n".join(gmvh_blocks) + f"\n\nTotal GMV/H : Rp {fmt_rp(total_gmv_per_h)}"

gpm_blocks = []
for sd in shifts_data:
    if sd["idx"] == 1 and not is_masuk_siang:
        gpm_blocks.append(
            f"{sd['host']}\n"
            f"GMV : Rp {fmt_rp(sd['net_gmv'])}\n"
            f"Views : {fmt_int(sd['net_views'])}\n"
            f"= Rp {fmt_rp(sd['net_gmv'])}/{fmt_int(sd['net_views'])}x1000\n"
            f"= Rp {fmt_rp(sd['gpm'])} / 1.000 views"
        )
    else:
        gpm_blocks.append(
            f"{sd['host']}\n"
            f"Selisih: Rp {fmt_rp(sd['net_gmv'])}\n"
            f"Views selisih: {fmt_int(sd['net_views'])}\n"
            f"= Rp {fmt_rp(sd['net_gmv'])}/{fmt_int(sd['net_views'])}x1000\n"
            f"= Rp {fmt_rp(sd['gpm'])} / 1.000 views"
        )
gpm_str = (
    "\n____________________\n".join(gpm_blocks)
    + f"\n\nTotal\nGMV per 1.000 Views (GPM)\nGMV: Rp {fmt_rp(session_gmv)}\n"
    f"Views: {fmt_int(session_views)}\n"
    f"= Rp {fmt_rp(session_gmv)}/{fmt_int(session_views)}x1000\n"
    f"= Rp {fmt_rp(total_gpm)} / 1.000 views"
)

top_sold_lines = []
for i in range(1, 4):
    nm = st.session_state[f"top_sold_{i}_name"].strip()
    qt = st.session_state[f"top_sold_{i}_qty"].strip()
    if nm:
        top_sold_lines.append(f"- {nm} ({qt or '0'})")
if not top_sold_lines:
    top_sold_lines = ["- "]

top_gmv_lines = []
for i in range(1, 4):
    nm = st.session_state[f"top_gmv_{i}_name"].strip()
    vl = parse_num(st.session_state[f"top_gmv_{i}_val"])
    qt = st.session_state[f"top_gmv_{i}_qty"].strip()
    if nm:
        if is_shopee:
            top_gmv_lines.append(f"- {nm} (Rp {fmt_rp(vl)})")
        else:
            top_gmv_lines.append(f"- {nm} (Rp {fmt_rp(vl)}) terjual {qt or '0'}")
if not top_gmv_lines:
    top_gmv_lines = ["- "]

summary_clean = st.session_state["summary_text"].strip() or "- "
issue_clean = st.session_state["issue_text"].strip() or "- "
action_clean = st.session_state["action_text"].strip() or "- "
insight_clean = st.session_state["insight_text"].strip() or "- "

if is_shopee:
    sh_clicked_lines = []
    for i in range(1, 6):
        item_txt = st.session_state[f"sh_top_clicked_{i}"].strip()
        sh_clicked_lines.append(f"- {item_txt}" if item_txt else "-  ()")

    sh_roas_dash_clean = st.session_state["shopee_roas_dash"].strip() or "0"
    ctr_disp = fmt_pct(ctr)

    final_report = f"""Tanggal: {format_tanggal_id(tgl_sesi)}
Jam: {st.session_state['jam_sesi']} (Shopee)
{st.session_state['operator']}

"Dashboard Overview with Point Detail

- Indirect GMV: Rp {fmt_rp(indirect_gmv)}
- Direct GMV: Rp {fmt_rp(direct_gmv)}
- Total Order: {fmt_int(total_order)}
- Unit Sold: {fmt_int(unit_sold)}
- Views: {fmt_int(overview_views)}
- PCU: {fmt_int(pcu)}

Summary Analytic & Rootcause

{summary_clean}"
"{host_eval_str}"
"{req_str}"
"ER (Engagement Rate): ({fmt_int(likes)}+{fmt_int(comments)}+{fmt_int(shares)})/{fmt_int(overview_views)}x100%
= {er:.2f}%"
"CTR (Product Click-Through Rate) : {ctr_disp}%
= {ctr_disp}%"
"CO / CVR (Checkout / Conversion Rate) -> Order / Views *100%: {fmt_int(total_order)}/{fmt_int(overview_views)}x100%
= {cvr:.2f}%"
AVD: {avd_str}
"{gmvh_str}"
"{gpm_str}"
"total:
Attributed GMV / Est. GMV
Attributed GMV: Rp {fmt_rp(indirect_gmv)}
Est. GMV: Rp {fmt_rp(direct_gmv)}
= {fmt_rp(indirect_gmv)}/{fmt_rp(direct_gmv)} x 100%
= {attr_est_ratio:.2f}%"
"ROAS : Direct GMV Rp {fmt_rp(direct_gmv)} / Ads Cost Rp {fmt_rp(ads_cost)} | ROAS Dashboard Iklan Live: {sh_roas_dash_clean}x"

"Product Traffic & Selection Insights ->
 Top Clicked:
{chr(10).join(sh_clicked_lines)}"
"Produk dengan Jumlah Terjual Tertinggi
{chr(10).join(top_sold_lines)}
Produk dengan Nilai Penjualan Tertinggi
{chr(10).join(top_gmv_lines)}"

"Toko
{fmt_pct(parse_num(st.session_state['sh_traf_toko'], True))}%
Tab Live & Video
{fmt_pct(parse_num(st.session_state['sh_traf_live'], True))}%
Beranda
{fmt_pct(parse_num(st.session_state['sh_traf_beranda'], True))}%
Riwayat Pesanan Pembeli
{fmt_pct(parse_num(st.session_state['sh_traf_riwayat'], True))}%
Rekomendasi
{fmt_pct(parse_num(st.session_state['sh_traf_rekomendasi'], True))}%
Lainnya
{fmt_pct(parse_num(st.session_state['sh_traf_lainnya'], True))}%"
"Viewer Profile
Identity
Pengikut
{fmt_pct(parse_num(st.session_state['sh_viewer_pengikut'], True))}%
Non-Pengikut
{fmt_pct(parse_num(st.session_state['sh_viewer_non_pengikut'], True))}%

Gender
Laki-laki
{fmt_pct(parse_num(st.session_state['sh_viewer_laki'], True))}%
Perempuan
{fmt_pct(parse_num(st.session_state['sh_viewer_perempuan'], True))}%
Tidak Diketahui
{fmt_pct(parse_num(st.session_state['sh_viewer_unknown'], True))}%

Customer Profile
Identity
Pengikut
{fmt_pct(parse_num(st.session_state['sh_cust_pengikut'], True))}%
Non-Pengikut
{fmt_pct(parse_num(st.session_state['sh_cust_non_pengikut'], True))}%

Gender
Laki-laki
{fmt_pct(parse_num(st.session_state['sh_cust_laki'], True))}%
Perempuan
{fmt_pct(parse_num(st.session_state['sh_cust_perempuan'], True))}%
Tidak Diketahui
{fmt_pct(parse_num(st.session_state['sh_cust_unknown'], True))}%"

"issue
{issue_clean}

action plan
{action_clean}

insight
{insight_clean}"
"""
else:
    final_report = f"""Tanggal: {format_tanggal_id(tgl_sesi)}
Jam: {st.session_state['jam_sesi']} (TikTok)
{st.session_state['operator']}

"Dashboard Overview with Point Detail

- Indirect GMV: Rp {fmt_rp(indirect_gmv)} (attributed GMV)
- Direct GMV: Rp {fmt_rp(direct_gmv)} (Est.GMV {fmt_m(direct_gmv)})
- Total Order: {fmt_int(total_order)} (attributed orders)
- Unit Sold: {fmt_int(unit_sold)} (attributed item sold)
- Views: {fmt_int(overview_views)}
- PCU: {fmt_int(pcu)}

Summary Analytic & Rootcause

{summary_clean}"
"{host_eval_str}"
"{req_str}"
"ER (Engagement Rate): ({fmt_int(likes)}+{fmt_int(comments)}+{fmt_int(shares)})/{fmt_int(overview_views)}x100%
= {er:.2f}%"
"CTR (Product Click-Through Rate) : ({fmt_int(product_clicks)}/{fmt_int(impressions)}x100%)
= {ctr:.2f}%"
"ATC (Add to Cart) Rate: {fmt_int(atc)}/{fmt_int(overview_views)}x100%
= {atc_rate:.2f}%"
"CO / CVR (Checkout / Conversion Rate) -> Order / Views *100%: {fmt_int(total_order)}/{fmt_int(overview_views)}x100%
= {cvr:.2f}%"
AVD: {avd_str}
"{gmvh_str}"
"{gpm_str}"
"total:
Attributed GMV / Est. GMV
Attributed GMV: Rp {fmt_rp(indirect_gmv)}
Est. GMV: Rp {fmt_rp(direct_gmv)}
= {fmt_rp(indirect_gmv)}/{fmt_rp(direct_gmv)} x 100%
= {attr_est_ratio:.2f}%"
"ROAS
Est. GMV / Ads Cost
= Rp {fmt_rp(direct_gmv)} / Rp {fmt_rp(ads_cost)}
= {roas:.2f}x"

"Product Traffic & Selection Insights ->
 Top Clicked: {st.session_state['top_clicked'].strip()}"
"Produk dengan Jumlah Terjual Tertinggi
{chr(10).join(top_sold_lines)}
Produk dengan Nilai Penjualan Tertinggi
{chr(10).join(top_gmv_lines)}"

"TRAFFIC SOURCE 

- For You Feed 
GMV: {fmt_pct(parse_num(st.session_state['fyf_gmv'], True))}% 
Impressions: {fmt_pct(parse_num(st.session_state['fyf_imp'], True))}% 
Views: {fmt_pct(parse_num(st.session_state['fyf_views'], True))}% 

- Search 
GMV: {fmt_pct(parse_num(st.session_state['search_gmv'], True))}% 
Impressions: {fmt_pct(parse_num(st.session_state['search_imp'], True))}% 
Views: {fmt_pct(parse_num(st.session_state['search_views'], True))}% 

- Other Channels 
GMV: {fmt_pct(parse_num(st.session_state['other_gmv'], True))}% 
Impressions: {fmt_pct(parse_num(st.session_state['other_imp'], True))}% 
Views: {fmt_pct(parse_num(st.session_state['other_views'], True))}% 

- Live Feed 
GMV: {fmt_pct(parse_num(st.session_state['live_gmv'], True))}% 
Impressions: {fmt_pct(parse_num(st.session_state['live_imp'], True))}% 
Views: {fmt_pct(parse_num(st.session_state['live_views'], True))}% 

Note: {st.session_state['traffic_note'].strip()}"
"Viewer Profile
Followers : {fmt_pct(parse_num(st.session_state['viewer_followers'], True))}%
Non-followers : {fmt_pct(parse_num(st.session_state['viewer_non_followers'], True))}%

Gender
Female : {fmt_pct(parse_num(st.session_state['viewer_female'], True))}%
Male : {fmt_pct(parse_num(st.session_state['viewer_male'], True))}%

Age
18-24 tahun : {fmt_pct(parse_num(st.session_state['viewer_age_18_24'], True))}%
25-34 tahun : {fmt_pct(parse_num(st.session_state['viewer_age_25_34'], True))}%
>34 tahun : {fmt_pct(parse_num(st.session_state['viewer_age_34_plus'], True))}%

Customer Profile
Followers : {fmt_pct(parse_num(st.session_state['cust_followers'], True))}%
Non-followers : {fmt_pct(parse_num(st.session_state['cust_non_followers'], True))}%

Gender
Female : {fmt_pct(parse_num(st.session_state['cust_female'], True))}%
Male : {fmt_pct(parse_num(st.session_state['cust_male'], True))}%

Age
18-24 tahun : {fmt_pct(parse_num(st.session_state['cust_age_18_24'], True))}%
25-34 tahun : {fmt_pct(parse_num(st.session_state['cust_age_25_34'], True))}%
>34 tahun : {fmt_pct(parse_num(st.session_state['cust_age_34_plus'], True))}%"

"issue
{issue_clean}

action plan
{action_clean}

insight
{insight_clean}"
"""

final_report = final_report.replace("—", "-").replace("–", "-")

hosts_joined = " / ".join(sd["host"] for sd in shifts_data)
host_scores_joined = " / ".join(f"{sd['avg_score']:.2f}" for sd in shifts_data)
excel_tsv_row = "\t".join([
    tgl_sesi.strftime("%Y-%m-%d"),
    st.session_state["platform"],
    st.session_state["jam_sesi"],
    st.session_state["operator"],
    hosts_joined,
    host_scores_joined,
    str(round(indirect_gmv)),
    str(round(direct_gmv)),
    str(round(total_order)),
    str(round(unit_sold)),
    str(round(overview_views)),
    str(round(pcu)),
    f"{er:.2f}%",
    f"{ctr:.2f}%",
    f"{cvr:.2f}%",
    avd_str,
    str(round(total_gmv_per_h)),
    str(round(total_gpm)),
    f"{roas:.2f}x",
])

# ==========================================
# BLOK 6: RINGKASAN KPI, EXCEL TSV & HASIL AKHIR
# ==========================================

section_badge("6", f"Ringkasan KPI & Hasil Akhir Laporan ({st.session_state['platform']})", "#6366F1")

card_1_cls = "kpi-card orange" if is_shopee else "kpi-card"
roas_sub = "Direct GMV / Ads Cost" if is_shopee else "Est. GMV / Ads Cost"

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="{card_1_cls}">
            <div class="kpi-label">Total GMV / Jam</div>
            <div class="kpi-val">Rp {fmt_rp(total_gmv_per_h)}</div>
            <div class="kpi-sub">Durasi aktif: {total_hours:g} jam</div>
        </div>
        <div class="kpi-card indigo">
            <div class="kpi-label">Total GPM</div>
            <div class="kpi-val">Rp {fmt_rp(total_gpm)}</div>
            <div class="kpi-sub">Per 1.000 views shift</div>
        </div>
        <div class="kpi-card pink">
            <div class="kpi-label">Engagement (ER)</div>
            <div class="kpi-val">{er:.2f}%</div>
            <div class="kpi-sub">Likes + Comment + Share</div>
        </div>
        <div class="kpi-card amber">
            <div class="kpi-label">Product CTR</div>
            <div class="kpi-val">{ctr:.2f}%</div>
            <div class="kpi-sub">{"Persentase Klik" if is_shopee else "Clicks / Impressions"}</div>
        </div>
        <div class="kpi-card emerald">
            <div class="kpi-label">Conversion (CVR)</div>
            <div class="kpi-val">{cvr:.2f}%</div>
            <div class="kpi-sub">{fmt_int(total_order)} orders</div>
        </div>
        <div class="kpi-card violet">
            <div class="kpi-label">ROAS (Hitung)</div>
            <div class="kpi-val">{roas:.2f}x</div>
            <div class="kpi-sub">{roas_sub}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("**1. Laporan Teks Bersih (Siap Copy-Paste)**")
st.caption("Klik ikon copy di pojok kanan atas kotak teks di bawah untuk menyalin seluruh laporan:")
st.code(final_report, language=None)
st.download_button(
    label=f"Download Laporan {st.session_state['platform']} (.txt)",
    data=final_report,
    file_name=f"Insight_{st.session_state['platform']}_{tgl_sesi.strftime('%Y%m%d')}.txt",
    mime="text/plain",
)

st.markdown("**2. Baris Rekap Excel / Google Sheets (1 Klik Copy -> Ctrl+V ke Sel Spreadsheet)**")
st.caption("Urutan kolom: Tanggal | Platform | Jam | Operator | Host | Skor Host | Indirect GMV | Direct GMV | Order | Unit Sold | Views | PCU | ER | CTR | CVR | AVD | GMV/H | GPM | ROAS")
st.code(excel_tsv_row, language=None)
