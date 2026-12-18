import base64
import hmac
import io
import json
import re
from datetime import date
import requests
import streamlit as st
from PIL import Image

st.set_page_config(page_title="Live Insight Report Builder", page_icon="📊", layout="wide")

GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.5-flash-lite"]

BULAN_ID = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April", 5: "Mei", 6: "Juni",
    7: "Juli", 8: "Agustus", 9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}


def get_secret(key: str) -> str:
    try:
        return str(st.secrets.get(key, "")).strip()
    except Exception:
        return ""


def check_password():
    expected = get_secret("APP_PASSWORD")
    if not expected or st.session_state.get("auth"):
        return
    pw = st.text_input("Password Tim", type="password")
    if st.button("Masuk", type="primary"):
        if hmac.compare_digest(pw, expected):
            st.session_state["auth"] = True
            st.rerun()
        st.error("Password salah.")
    st.stop()


def parse_num(val) -> float:
    if val is None:
        return 0.0
    s = re.sub(r"(?i)rp|%|\s", "", str(val))
    mult = 1.0
    if s.lower().endswith("m"):
        mult, s = 1_000_000.0, s[:-1]
    elif s.lower().endswith("k"):
        mult, s = 1_000.0, s[:-1]
    if "," in s and "." in s:
        s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "").replace(",", ".")
    elif "." in s and len(s.split(".")[-1]) == 3:
        s = s.replace(".", "")
    elif "," in s and len(s.split(",")[-1]) == 3:
        s = s.replace(",", "")
    else:
        s = s.replace(",", ".")
    try:
        return float(s) * mult
    except ValueError:
        return 0.0


def fmt_rp(n: float) -> str:
    return f"{round(n):,}".replace(",", ".")


def list_gemini_models(api_key: str) -> list[str]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        r = requests.get(url, timeout=20)
        if not r.ok:
            return []
        models = r.json().get("models", [])
        names = []
        for m in models:
            name = str(m.get("name", "")).replace("models/", "")
            methods = m.get("supportedGenerationMethods", [])
            if "generateContent" in methods and "flash" in name and "image" not in name and "tts" not in name:
                names.append(name)
        return names
    except Exception:
        return []


def extract_gemini(api_key: str, files: list, platform: str) -> dict:
    discovered = list_gemini_models(api_key)
    models_to_try = []
    for m in GEMINI_MODELS + discovered:
        if m and m not in models_to_try:
            models_to_try.append(m)

    prompt = (
        f"Baca screenshot dashboard {platform} Live ini. Kembalikan HANYA JSON valid tanpa teks lain "
        "dengan kunci: indirect_gmv, direct_gmv, total_order, unit_sold, views, pcu, avd, likes, comments, shares, ads_cost. "
        "Jika tidak terlihat, isi string kosong."
    )
    parts = [{"text": prompt}]
    for f in files:
        f.seek(0)
        img = Image.open(f).convert("RGB")
        if max(img.size) > 1600:
            img.thumbnail((1600, 1600))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}})

    last_err = ""
    for model in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        r = requests.post(
            url,
            json={"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"}},
            timeout=60,
        )
        if r.status_code == 429:
            last_err = f"{model} kena batas kuota (429)"
            continue
        if not r.ok:
            last_err = f"{model} error {r.status_code}: {r.text[:120]}"
            continue
        txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        m = re.search(r"\{.*\}", txt, flags=re.DOTALL)
        return json.loads(m.group(0) if m else txt)
    raise RuntimeError(last_err or "Gagal membaca gambar dari Gemini.")


check_password()

api_key = get_secret("GEMINI_API_KEY")
with st.sidebar:
    st.markdown("### Status API")
    if api_key:
        st.success("GEMINI_API_KEY terbaca dari Secrets.")
    else:
        api_key = st.text_input("Tempel GEMINI_API_KEY (sementara)", type="password")

platform = st.radio("Platform", ["TikTok", "Shopee"], horizontal=True)
tgl = st.date_input("Tanggal", value=date.today())
operator = st.text_input("Operator", value="Arman")

imgs = st.file_uploader("Upload screenshot dashboard", type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True)
if st.button("Ekstrak dari Screenshot", type="primary"):
    if not api_key:
        st.warning("Isi GEMINI_API_KEY dulu di Secrets atau sidebar.")
    elif not imgs:
        st.warning("Pilih minimal 1 gambar.")
    else:
        try:
            data = extract_gemini(api_key, imgs, platform)
            for k in ["indirect_gmv", "direct_gmv", "total_order", "unit_sold", "views", "pcu", "avd", "likes", "comments", "shares", "ads_cost"]:
                if data.get(k) is not None and str(data.get(k)).strip() != "":
                    st.session_state[k] = str(data[k]).strip()
            st.success("Berhasil diekstrak. Cek angka di bawah.")
        except Exception as e:
            st.error(f"Gagal: {e}")

fields = ["indirect_gmv", "direct_gmv", "total_order", "unit_sold", "views", "pcu", "avd", "likes", "comments", "shares", "ads_cost"]
cols = st.columns(3)
for idx, k in enumerate(fields):
    cols[idx % 3].text_input(k, key=k)

ind = parse_num(st.session_state.get("indirect_gmv"))
dir_gmv = parse_num(st.session_state.get("direct_gmv"))
ords = parse_num(st.session_state.get("total_order"))
views = parse_num(st.session_state.get("views"))
ads = parse_num(st.session_state.get("ads_cost"))
cvr = (ords / views * 100) if views else 0.0
roas = (dir_gmv / ads) if ads else 0.0

report = (
    f"Tanggal: {tgl.day} {BULAN_ID[tgl.month]} {tgl.year} ({platform})\n"
    f"Operator: {operator}\n"
    f"- Indirect GMV: Rp {fmt_rp(ind)}\n"
    f"- Direct GMV: Rp {fmt_rp(dir_gmv)}\n"
    f"- Order: {round(ords)} | Views: {round(views)} | CVR: {cvr:.2f}%\n"
    f"- ROAS: {roas:.2f}x"
)
st.code(report, language=None)
