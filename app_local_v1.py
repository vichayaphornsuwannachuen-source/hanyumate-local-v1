import streamlit as st
import json
import requests
import random

# ========================= PAGE CONFIG =========================
st.set_page_config(page_title="HanyuMate — HSK Vocabulary & Quiz", page_icon="🎓", layout="centered")

# ========================= UI LANGUAGE TOGGLE =========================
ui_en = st.toggle("สลับ UI เป็นภาษาอังกฤษ", value=False)
TXT = {
    "quiz_mode_th": "แบบทดสอบคำศัพท์",
    "quiz_mode_en": "Vocabulary Quiz",
    "next_th": "ถัดไป ➡️",
    "next_en": "Next ➡️",
    "prev_th": "⬅️ ย้อนกลับ",
    "prev_en": "⬅️ Previous",
    "check_th": "ตรวจคำตอบ ✅",
    "check_en": "Check Answer ✅",
    "score_th": "คะแนนรวม",
    "score_en": "Total Score"
}

# ========================= LOAD VOCAB =========================
@st.cache_data
def load_vocab(level):
    with open(f"data/hsk{level}.json", "r", encoding="utf-8") as f:
        return json.load(f)

# ========================= OLLAMA EXPLAIN FUNCTION =========================
def explain_with_ollama(question):
    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/chat",
            json={
                "model": "phi3",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a Chinese tutor who explains meanings in both Thai and English. Give short grammar explanations and 1-2 example sentences."
                    },
                    {"role": "user", "content": question}
                ],
                "stream": False
            },
            timeout=60
        )
        data = response.json()
        return data["message"]["content"]
    except Exception as e:
        return f"⚠️ ไม่สามารถเรียก Ollama API ได้: {e}"

# ========================= APP BODY =========================
st.title("HanyuMate — HSK1–3 Vocab & Quiz")

level = st.selectbox("เลือกระดับ / Level", ["1", "2", "3"])
vocab = load_vocab(level)

# SESSION STATES
if "index" not in st.session_state:
    st.session_state.index = 0
if "score" not in st.session_state:
    st.session_state.score = 0
if "answers" not in st.session_state:
    st.session_state.answers = [None] * len(vocab)
if "show_explanation" not in st.session_state:
    st.session_state.show_explanation = False

# GET CURRENT WORD
word = vocab[st.session_state.index]
st.markdown(f"### {st.session_state.index+1}. {word['hanzi']} ({word['pinyin']})")

# ========================= QUIZ SECTION =========================
choices = word["choices"]
correct_answer = word["answer"]

selected = st.radio("เลือกคำแปลที่ถูกต้อง / Choose the correct meaning:", choices, key=f"q_{st.session_state.index}")
st.session_state.answers[st.session_state.index] = selected

# ========================= CHECK ANSWER =========================
if st.button(TXT["check_en"] if ui_en else TXT["check_th"]):
    if selected == correct_answer:
        st.success(f"✅ ถูกต้อง! {word['hanzi']} ({word['pinyin']}) = {correct_answer}")
        st.session_state.score += 1
    else:
        st.error(f"❌ ผิดจ้า คำตอบที่ถูกคือ: {correct_answer}")
    with st.spinner("กำลังอธิบายคำตอบด้วย AI ..."):
        explanation = explain_with_ollama(
            f"อธิบายคำว่า {word['hanzi']} ({word['pinyin']}) หมายถึงอะไร ใช้อย่างไรในภาษาจีน พร้อมตัวอย่างประโยค"
        )
    st.info(explanation)
    st.session_state.show_explanation = True

# ========================= NAVIGATION =========================
col1, col2 = st.columns(2)
with col1:
    if st.button(TXT["prev_en"] if ui_en else TXT["prev_th"]) and st.session_state.index > 0:
        st.session_state.index -= 1
        st.session_state.show_explanation = False

with col2:
    if st.button(TXT["next_en"] if ui_en else TXT["next_th"]) and st.session_state.index < len(vocab) - 1:
        st.session_state.index += 1
        st.session_state.show_explanation = False

# ========================= SCORE =========================
st.divider()
st.write(f"📊 {TXT['score_en'] if ui_en else TXT['score_th']}: {st.session_state.score}/{len(vocab)}")

st.caption("💡 เฉลยพร้อมคำอธิบายโดย Ollama (phi3) | AI Grammar Support Enabled")
