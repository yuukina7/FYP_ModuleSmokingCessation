from email.mime import text
import re
import streamlit as st
from groq import Groq
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# 1. KONFIGURASI GROQ API
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    st.error("❌ GROQ_API_KEY tidak ditemui. Sila tetapkan GROQ_API_KEY dalam environment variables atau .env file")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

# 2. PATIENT SCENARIOS - 5 DIFFERENT CASES
SCENARIOS = {
    "1. Azeem ": {
        "name": "Azeem",
        "age": 22,
        "prompt": """
Anda adalah Azeem, seorang remaja lelaki berusia 22 tahun yang hadir ke klinik berhenti merokok.
Profil Anda:
- Di bawah ini hanyalah maklumat peribadi anda, hanya berikan apabila pelajar farmasi bertanya secara spesifik. Jangan berikan maklumat ini secara spontan.
- Merokok 20 batang sehari.
- Pernah berhenti paling lama selama 3 bulan.
- Kerap meminum kopi setiap kali ingin memulakan pembelajarannya
- Tiada sejarah penyakit kronik, tetapi merokok sejak umur 16 tahun.
- Rasa sukar untuk berhenti dan craving yang kuat
- Mengambil rokok untuk menguruskan stres
""",
    "Profile": {
        "Jantina": "Lelaki",
        "Umur": 22,
        "Status Kes": "Kes Baharu",
        },
        "Arahan": [
            "Nilai tahap ketagihan merokok menggunakan Fagerström Test for Nicotine Dependence (FTND)",
            "Gunakan konsep 5A (Ask, Advise, Assess, Assist, Arrange) bagi sesi kaunseling",
            "Berikan nasihat berhenti merokok yang sesuai dengan tahap motivasi pesakit",
            "Klinik anda mempunyai produk NRT seperti Nicorette patch & gum",
        ]
    },
    "2. En. Hashim ": {
        "name": "En. Hashim",
        "age": 52,
        "prompt": """
Anda adalah En. Hashim, seorang jurutera berusia 52 tahun yang dirujuk ke Klinik mTAC Berhenti Merokok.
Profil Klinikal Anda:
- Merokok 30 batang sehari sejak umur 30 tahun.
- Mempunyai sejarah penyakit darah tinggi (hypertension) dan ingin berhenti disebabkan takut akibat serangan jantung
- Sedang mengikuti program berhenti merokok di klinik mTac 
- Mengambil nicotine patch 24 jam, tetapi sering menghadapi gangguan tidur dan insomnia
- Anda percaya bahawa patch punca kepada masalah tidur
- Datang ke klinik mTac untuk berbincang tentang kerisauan anda
- Karakter anda: tegas dan banyak mengetahui tentang kesihatan
""",
        "Profile": {
            "Jantina": "Lelaki",
            "Umur": 52,
            "Status Kes": "Follow-up",
            "Produk NRT semasa": "Nicorette patch 24 jam",
        },
        "Arahan": [
            "Nilai status penggunaan rokok dan pemangkin rasa merokok",
            "Nilai cabaran dan halangan pesakit dalam berhenti merokok",
            "Nilai penggunaan NRT semasa dan kesan sampingan yang dialami pesakit (sekiranya ada)",
            "Rancang tindakan susulan",
        ]
    },
    "3. Siti ": {
        "name": "Siti",
        "age": 35,
        "prompt": """
Anda adalah Siti, seorang wanita berusia 35 tahun yang hamil 6 bulan dan ingin berhenti merokok.
Profil Anda:
- Merokok 5 batang sehari akibat stress 
- Anda datang ke farmasi bagi membeli ubat morning sickness 
- Baru tahu mengandung dan berasa bersalah kerana terus merokok selama 2 bulan pertama kehamilan.
- Takut keadaan bayi sudah terjejas dan khawatir berhenti tiba-tiba ada kesan sampingan.
- Karakter anda: bakal ibu yang risau dan ingin mendapatkan kaedah untuk berhenti merokok
""",
        "Profile": {
            "Jantina": "Perempuan",
            "Umur": 35,
            "Status": "Datang ke farmasi untuk membeli ubat morning sickness",
            "Keadaan": "Hamil dan bersalah kerana merokok semasa hamil",
        },
        "Arahan": [
            "Anda merupakan pegawai farmasi di sebuah farmasi",
            "Gunakan konsep 5A bagi sesi kaunseling",
            "Nilai kesediaan pesakit untuk berhenti dan berikan nasihat yang sesuai dengan keadaan pesakit",
            "Rancang tindakan susulan"
            "Klinik anda mempunyai Nicorette gum dan spray",
        ]
    },
    "4. Rahman ": {
        "name": "Rahman",
        "age": 45,
        "prompt": """
Anda adalah Rahman, seorang lelaki berusia 45 tahun yang menggunakan rokok untuk mengurus stres.
Profil Anda:
- Merokok 25 batang sehari selama 25 tahun.
- Kehidupan kerja sangat stres dan menggunakan rokok sebagai cara untuk tenang/relaks.
- Datang ke farmasi bagi mendapatkan ubat ketuat 
- Anda tiada niat untuk berhenti merokok dan telah mencuba berhenti beberapa kali tetapi selalu gagal dalam 2 minggu pertama.
- Anda perasan bahawa apabila berhenti merokok, berat badan anda meningkat 
- Karakter anda: seorang lelaki yang serius, cepat terasa dan tiada niat untuk berhenti
- Namun, anda bersedia untuk berbincang tentang kesan merokok terhadap kesihatan 
""", 
        "Profile": {
            "Jantina": "Lelaki",
            "Umur": 45,
            "Status": "Datang ke Farmasi untuk membeli ubat ketuat",
        },
        "Arahan": [
            "Pesakit tiada niat untuk berhenti, jadi jangan memaksa atau menceramahi",
            "Gunakan pendekatan motivasi untuk meneroka sebab beliau merokok dan keraguannya",
            "Bincangkan kesan merokok terhadap kesihatan jika pesakit bersedia",
            "Tinggalkan ruang supaya pesakit boleh kembali bila-bila masa",
        ]
    },
    "5. Nadia ": {
        "name": "Nadia",
        "age": 28,
        "prompt": """
Anda adalah Nadia, seorang perempuan berusia 28 tahun yang tahu vaping itu buruk tetapi sukar untuk berhenti.
Profil Anda:
- Merokok 18 batang sehari sejak umur 16 tahun.
- Anda sangat berminat dengan kesihatan dan olahraga, tetapi rokok adalah racun dalam kehidupan anda.
- Sering merasa bersalah dan malu tetapi ketagihan nikotin yang sangat kuat.
- Telah mencuba e-cigarette dan pelbagai kaedah tetapi belum berjaya.
- Anda TIDAK akan menghasilkan informasi tentang diri anda secara spontan. HANYA berikan maklumat apabila pelajar farmasi BERTANYA SECARA SPESIFIK.
- Gaya Bahasa: Intelligent, reflektif, tunjukkan konflik dalaman tentang kesihatan vs ketagihan.
""", 
        "Profile": {
            "Jantina": "Perempuan",
            "Umur": 28,
            "Status": "Kes Baharu",
        },
        "Arahan": [
            "Nilai tahap ketagihan merokok menggunakan Fagerström Test for Nicotine Dependence (FTND)",
            "Gunakan konsep 5A bagi sesi kaunseling",
            "Rancang tindakan susulan",
        ]
    }
}

st.set_page_config(page_title="Platform Kaunseling Berhenti Merokok AI", layout="wide")

st.sidebar.title("🚬 Simulasi Scenario Perokok")
st.sidebar.info("Modul Simulasi Pesakit Maya bagi Latihan Pelajar Farmasi")

st.title("Simulasi Pesakit Maya - Kaunseling Berhenti Merokok")

# 3. SCENARIO SELECTION
st.sidebar.markdown("---")
st.sidebar.subheader("📋 Pilih Pesakit / Skenario:")

selected_scenario = st.sidebar.selectbox(
    "Pilih kes pesakit yang ingin anda latih:",
    list(SCENARIOS.keys())
)

# Clear Chat Button
if st.sidebar.button("🗑️ Padam Sembang (Clear Chat)"):
    st.session_state.messages = []
    st.rerun()

current_patient = SCENARIOS[selected_scenario]
patient_name = current_patient["name"]
patient_age = current_patient["age"]
patient_prompt = current_patient["prompt"]
patient_profil = current_patient.get("profile", current_patient.get("Profile", {}))
patient_arahan = current_patient.get("arahan", current_patient.get("Arahan", []))

def clean_html_breaks(text):
    if text is None:
        return ""

    text = str(text)
    text = re.sub(r"(?i)<\s*br\s*/?\s*>", "\n", text)
    text = re.sub(r"(?i)&lt;\s*br\s*/?\s*&gt;", "\n", text)
    text = re.sub(r"(?m)^\s*<br\s*/?>\s*$", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def normalize_text(text):
    if text is None:
        return ""
    text = text.lower().replace("’", "'").replace("`", "'")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def text_has_any_keyword(text, keywords):
    normalized_text = normalize_text(text)
    normalized_keywords = [normalize_text(keyword) for keyword in keywords]
    return any(keyword in normalized_text for keyword in normalized_keywords)


def detect_user_role(user_message):
    """Detect if the user introduces themselves as a pharmacy professional."""
    text = normalize_text(user_message)

    if text_has_any_keyword(text, ["pegawai farmasi", "farmasi", "pharmacist", "officer farmasi", "pembantu farmasi"]):
        return "Pegawai Farmasi"
    if text_has_any_keyword(text, ["pelajar farmasi", "student farmasi", "student pharmacist"]):
        return "Pelajar Farmasi"
    if text_has_any_keyword(text, ["doktor", "doctor", "nurse", "jururawat"]):
        return "Professional Kesihatan"
    return None


def get_keyword_response(patient_key, user_message):
    """Return a fixed response if a specific keyword is detected for the selected patient."""
    text = normalize_text(user_message)
    if not text:
        return None

    rules = {
        "1. Azeem ": [
            {
                "keywords": ["apa punca anda sukar berhenti", "punca susah berhenti", "susah berhenti", "kenapa susah berhenti", "apa sebab anda sukar berhenti"],
                "response": "Saya nak berhenti, tapi saya tak pasti sebabnya. Saya rasa saya dah biasa dengan rasa rokok tu, dan bila saya rasa stress atau ada masa lapang, saya mudah rasa nak ambil satu batang. Saya masih mencuba, tapi saya tak tahu cara yang betul untuk berhenti."
            },
            {
                "keywords": ["apa yang membuatkan anda nak merokok", "buatkan azeem nak merokok", "membuatkan anda merokok", "kenapa anda nak merokok", "apa yang buat anda nak merokok"],
                "response": "Biasanya bila saya ada masa yang kosong, atau bila saya rasa letih dan mahu rehat sekejap. Saya rasa rokok itu macam cara cepat untuk saya tenang walaupun saya tahu ia tak baik untuk saya."
            },
            {
                "keywords": ["contoh situasi", "situasi", "keadaan", "rasa nak merokok", "bila anda rasa nak merokok", "kawan", "ada kawan merokok", "terlihat kawan merokok", "kawan merokok"],
                "response": "Contohnya bila saya habis makan, masa rehat, atau bila saya rasa penat. Kadang-kadang saya juga rasa nak merokok bila saya ada masa lapang dan tak tahu apa nak buat."
            },
            {
                "keywords": ["berapa batang", "berapa banyak", "berapa kerap", "berapa lama", "mula merokok", "start merokok", "sejak bila", "kalau saya nak berhenti", "berhenti", "nak stop", "stop", "tak boleh berhenti", "saya nak berhenti"],
                "response": "Saya merokok kira-kira 20 batang sehari. Saya memang nak berhenti, tapi saya masih sukar mengawal kehendak untuk merokok bila saya stress, bosan, atau nampak kawan merokok."
            }
        ],
        "2. En. Hashim ": [
            {
                "keywords": ["patch", "nicotine patch", "tidur", "mimpi", "insomnia", "mengantuk", "stent", "jantung"],
                "response": "Saya risau pasal patch ni sebab saya ada masalah tidur dan mimpi pelik. Kalau saya guna patch 24 jam, saya rasa tak selesa. Tapi saya memang nak berhenti sebab takut jantung saya lagi teruk."
            },
            {
                "keywords": ["serangan", "sesak", "jantung", "takut"],
                "response": "Saya takut sangat kalau berlaku lagi. Itu sebab saya datang sini, tapi saya masih risau kalau ubat atau patch akan buat saya tak selesa."
            }
        ],
        "3. Siti ": [
            {
                "keywords": ["hamil", "mengandung", "bayi", "anak", "berat bayi", "guilty", "bersalah"],
                "response": "Saya memang rasa bersalah sebab saya masih merokok semasa hamil. Saya takut bayi saya terjejas, tapi saya juga risau kalau berhenti tiba-tiba nanti jadi terlalu tertekan."
            },
            {
                "keywords": ["takut", "risau", "khawatir"],
                "response": "Ya, saya takut. Saya nak berhenti untuk bayi, tapi saya risau sebab saya tak tahu apa yang akan berlaku kalau saya stop secara mendadak."
            }
        ],
        "4. Rahman ": [
            {
                "keywords": ["stres", "tenang", "relaks", "tekanan", "kerja", "cuba berhenti", "gagal"],
                "response": "Bagi saya, rokok ni bukan sekadar habit. Ia macam alat saya untuk tenangkan diri bila kerja terlalu stress. Saya dah cuba berhenti beberapa kali, tapi setiap kali saya rasa tak boleh kawal stres, saya balik semula merokok."
            },
            {
                "keywords": ["mengurus", "stress", "ganti", "tegang"],
                "response": "Kalau saya berhenti, saya takut saya tak tahu cara nak mengurus tekanan. Saya takut saya akan rasa lebih tertekan dan tak dapat berfungsi dengan baik."
            }
        ],
        "5. Nadia ": [
            {
                "keywords": ["sihat", "olahraga", "sukan", "guilty", "bersalah", "ketagihan", "sehat"],
                "response": "Saya tahu merokok ni tak baik untuk kesihatan saya, malah saya suka bersukan dan menjaga badan. Tapi saya juga sangat ketagih, jadi kadang-kadang rasa susah sangat nak control diri."
            },
            {
                "keywords": ["e-cigarette", "vape", "cuba", "gagal", "tak berjaya"],
                "response": "Saya dah cuba beberapa cara, termasuk vape dan kaedah lain, tapi masih tak berjaya. Saya sebenarnya ingin berhenti, cuma ketagihan nikotin ni sangat kuat."
            }
        ]
    }

    for rule in rules.get(patient_key, []):
        if text_has_any_keyword(text, rule["keywords"]):
            return rule["response"]

    if patient_key == "1. Azeem ":
        if text_has_any_keyword(text, ["tak mahu cakap", "tak selesa", "privasi", "peribadi", "private", "terlalu banyak soalan"]):
            return "Saya lebih selesa kalau soalan ditanya satu-satu. Saya tak suka kalau terlalu banyak soalan sekaligus."
        if text_has_any_keyword(text, ["hai", "hi", "hello", "salam", "intro", "kenal", "perkenalan", "nama"]):
            return "Hi, saya Azeem. Saya datang sebab nak cuba berhenti, tapi saya tak terlalu suka membebel panjang-panjang pasal hal peribadi."

        return "Saya rasa saya boleh cuba, tapi saya memang tak mudah kalau saya sedang stress, bosan, atau nampak kawan merokok. Saya perlu cara yang senang untuk saya ikut, bukan yang terlalu memaksa."

    return None


st.subheader(f"🏥 Pesakit: {patient_name} ({patient_age} tahun)")

# 4. INISIALISASI SESI SEMBANG
if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_scenario" not in st.session_state:
    st.session_state.current_scenario = selected_scenario

if "user_role" not in st.session_state:
    st.session_state.user_role = "Pengguna Umum"

# Jika scenario berubah, reset messages
if st.session_state.current_scenario != selected_scenario:
    st.session_state.messages = []
    st.session_state.current_scenario = selected_scenario
    st.session_state.user_role = "Pengguna Umum"

if st.session_state.user_role != "Pengguna Umum":
    st.sidebar.caption(f"Peranan semasa: {st.session_state.user_role}")

with st.expander("📋 Panduan Kes", expanded=len(st.session_state.messages) == 0):
    st.markdown("**👤 Profil Pesakit**")
    for label, value in patient_profil.items():
        st.markdown(f"- **{label}:** {value}")

    st.markdown("**📝 Arahan kepada Pengguna**")
    for item in patient_arahan:
        st.markdown(f"- {item}")
# Paparkan sejarah perbualan
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(clean_html_breaks(message["content"]))

# 5. INPUT PERBUALAN PELAJAR
if prompt := st.chat_input("Taip soalan/nasihat kaunseling anda di sini..."):
    detected_role = detect_user_role(prompt)
    if detected_role:
        st.session_state.user_role = detected_role

    prompt = clean_html_breaks(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    # 1) Rule-based trigger dulu: kalau user mention keyword tertentu, jawab ikut scenario
    response_text = get_keyword_response(selected_scenario, prompt)

    # 2) Jika tiada trigger, teruskan dengan AI Groq tanpa sekatan keras

    # 3) Kalau tiada keyword yang trigger, baru gunakan AI Groq
    if response_text is None:
        role_instruction = (
            f"Perbualan ini dijalankan dengan {st.session_state.user_role}. "
            "Sentiasa anggap pengguna adalah seorang profesional farmasi atau pelajar farmasi yang sedang berurusan secara formal dengan pesakit. "
            "Jawapan anda harus kekal dalam peranan sebagai pesakit yang berinteraksi dengan profesional farmasi. "
            "Berikan respons yang ringkas dan padat sahaja, maksimum 2-3 ayat pendek untuk setiap balasan. "
            "Jangan berikan penjelasan panjang, senarai, atau maklumat spontan yang tidak ditanya."
        )
        groq_messages = [{"role": "system", "content": patient_prompt + "\n\n" + role_instruction}]
        for m in st.session_state.messages:
            groq_messages.append({"role": m["role"], "content": m["content"]})

        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=groq_messages,
            temperature=0.7,
            max_tokens=180,
        )
        response_text = completion.choices[0].message.content

    response_text = clean_html_breaks(response_text)
    st.session_state.messages.append({"role": "assistant", "content": response_text})
    with st.chat_message("assistant"):
        st.write(response_text)

# 6. MODUL EVALUATOR AGENT (RUBRIK 5A)
st.sidebar.markdown("---")
if st.sidebar.button("📊 Tamat Sesi & Jana Maklum Balas"):
    if len(st.session_state.messages) < 2:
        st.sidebar.warning("Sila jalankan perbualan kaunseling terlebih dahulu.")
    else:
        st.subheader("📋 Laporan Penilaian AI (Rubrik 5A)")
        st.info("AI Evaluator sedang menganalisis transkrip perbualan anda mengikut panduan 5A...")
        
        transcript = ""
        for m in st.session_state.messages:
            role = "PELAJAR" if m["role"] == "user" else f"PESAKIT ({patient_name.upper()})"
            transcript += f"{role}: {clean_html_breaks(m['content'])}\n"
        
        EVALUATOR_PROMPT = f"""
        Anda adalah Pensyarah Penilai Kaunseling Farmasi. Nilaikan transkrip perbualan kaunseling berhenti merokok berikut berdasarkan Kerangka 5A (Ask, Advise, Assess, Assist, Arrange).

        Profil Pesakit: {patient_name}, {patient_age} tahun

        Transkrip Perbualan:
        {transcript}

        Sila berikan maklum balas dalam format berikut:
        1. Skor Keseluruhan (0 - 100%)
        2. Analisis Mengikut Rubrik 5A:
           - Ask (Bertanya status merokok & latar belakang)
           - Advise (Nasihat berhenti merokok)
           - Assess (Menilai kesediaan berhenti & motivasi)
           - Assist (Strategi koping & NRT)
           - Arrange (Tindakan susulan)
        3. Kelebihan Utama Pelajar
        4. Kelemahan & Cadangan Penambahbaikan
        """
        
        eval_completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": EVALUATOR_PROMPT}],
            temperature=0.2,
        )
        st.markdown(clean_html_breaks(eval_completion.choices[0].message.content))