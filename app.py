import streamlit as st
from PIL import Image
import pandas as pd
from datetime import datetime
from pathlib import Path

st.set_page_config(page_title="DrenajGöz", page_icon="🌧️", layout="wide")

st.markdown("""
<style>
.block-container {max-width: 1050px; padding-top: 1.2rem; padding-bottom: 2rem;}
.hero {padding: 1.3rem; border-radius: 18px; background: linear-gradient(120deg,#073b4c,#118ab2); color:white;}
.hero h1 {margin:0; font-size:2.2rem;}
.hero p {margin:.4rem 0 0 0; opacity:.95;}
.small-note {color:#64748b; font-size:.9rem;}
div[data-testid="stMetric"] {background:#f1f5f9; padding:12px; border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🌧️ DrenajGöz</h1>
<p>Yağış suyu drenajlarının vəziyyətinin müşahidəsi və elmi tədqiqi</p>
</div>
""", unsafe_allow_html=True)

st.write("")
tab1, tab2, tab3 = st.tabs(["📷 Yoxlama", "🧪 Eksperiment", "ℹ️ Layihə haqqında"])

with tab1:
    st.subheader("Drenajın fotoşəklini əlavə et")
    st.info("Bu ilkin prototipdir. Hazırda real AI modeli qoşulmayıb; sistem fotoşəkilləri toplayır və tədqiqat qeydlərini saxlayır. AI nəticəsi model öyrədildikdən və sınaqdan keçirildikdən sonra aktivləşdiriləcək.")
    uploaded = st.file_uploader("Drenajın şəklini seç", type=["jpg", "jpeg", "png"])
    col1, col2 = st.columns(2)
    with col1:
        area = st.text_input("Ərazi / küçə (məsələn, Bakı, ...)")
        lat = st.text_input("Enlik (istəyə bağlı)")
    with col2:
        lon = st.text_input("Uzunluq (istəyə bağlı)")
        notes = st.text_area("Müşahidə qeydi", placeholder="Məsələn: barmaqlıq yarpaq və plastiklə örtülüb...")
    blockage = st.select_slider("Tədqiqatçı tərəfindən vizual tutulma qiyməti", options=["0%", "25%", "50%", "75%", "100%"], value="0%")
    if uploaded:
        image = Image.open(uploaded)
        st.image(image, caption="Yüklənmiş drenaj şəkli", use_container_width=True)
    if st.button("Müşahidəni qeyd et", type="primary", disabled=uploaded is None):
        record = {
            "tarix_vaxt": datetime.now().isoformat(timespec="seconds"),
            "fayl_adi": uploaded.name,
            "erazi": area,
            "enlik": lat,
            "uzunluq": lon,
            "vizual_tutulma": blockage,
            "qeyd": notes
        }
        csv_path = Path("data/observations.csv")
        df = pd.DataFrame([record])
        if csv_path.exists():
            df.to_csv(csv_path, mode="a", header=False, index=False, encoding="utf-8-sig")
        else:
            df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        st.success("Müşahidə qeydə alındı. Bu qeyd elmi datasetin ilkin hissəsidir.")

with tab2:
    st.subheader("Laboratoriya eksperimenti")
    st.write("Məqsəd: müxtəlif tutulma səviyyələrinin drenajdan suyun keçmə vaxtına təsirini ölçmək.")
    st.markdown("""
    **Tövsiyə olunan sınaq protokolu**
    1. Eyni model drenaj nümunəsi və eyni həcmdə su istifadə et.
    2. 0%, 25%, 50%, 75% və 100% tutulma vəziyyətlərini hazırla.
    3. Hər səviyyədə ən azı 5 təkrar ölçmə apar.
    4. Su keçmə vaxtını saniyə ilə qeyd et.
    5. Hər sınaqda su həcmini, səthin meylini və materialı sabit saxla.
    """)
    with st.form("experiment_form"):
        e_level = st.selectbox("Tutulma səviyyəsi", [0, 25, 50, 75, 100])
        water = st.number_input("Su həcmi (ml)", min_value=1, value=1000, step=100)
        seconds = st.number_input("Suyun axma vaxtı (saniyə)", min_value=0.1, value=10.0, step=0.1)
        trial = st.number_input("Təkrar nömrəsi", min_value=1, value=1, step=1)
        submitted = st.form_submit_button("Eksperiment nəticəsini qeyd et")
        if submitted:
            rec = {"tarix_vaxt": datetime.now().isoformat(timespec="seconds"),
                   "tutulma_faizi": e_level, "su_hecmi_ml": water,
                   "axma_vaxti_s": seconds, "tekrar": trial}
            p = Path("data/experiments.csv")
            pd.DataFrame([rec]).to_csv(p, mode="a" if p.exists() else "w",
                                       header=not p.exists(), index=False, encoding="utf-8-sig")
            st.success("Eksperiment nəticəsi saxlanıldı.")
    exp_path = Path("data/experiments.csv")
    if exp_path.exists():
        exp = pd.read_csv(exp_path)
        st.dataframe(exp, use_container_width=True)
        st.download_button("Eksperiment cədvəlini yüklə (CSV)", exp.to_csv(index=False).encode("utf-8-sig"),
                           "drenajgoz_experiment.csv", "text/csv")

with tab3:
    st.subheader("Layihənin elmi məqsədi")
    st.write("DrenajGöz Bakı şəhərində yağış suyu drenajlarının vizual vəziyyətini sənədləşdirmək və drenajın tutulma göstəricisi ilə suötürmə performansı arasındakı əlaqəni araşdırmaq üçün hazırlanır.")
    st.markdown("""
    **Tədqiqat sualı:** Drenajın vizual tutulma faizi onun suötürmə qabiliyyətinin azalmasını nə dərəcədə izah edə bilər?

    **Elmi dürüstlük qeydi:** Fotoşəkildən görünən tutulma faizi suötürmə qabiliyyətinin birbaşa ölçüsü deyil. Bu əlaqə laboratoriya təcrübələri ilə yoxlanmalı, daha sonra etiketlənmiş şəkillərlə AI modeli öyrədilməlidir.
    """)
    st.caption("DrenajGöz — ilkin tədqiqat prototipi. Real AI diaqnostikası növbəti mərhələdə hazırlanacaq.")
