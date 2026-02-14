from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import pytesseract
from PIL import Image
import os
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- CHATBOT LOGIC ----------------
def medical_bot(text):
    text = text.lower()

    # ================= FRIENDLY CHAT =================
    if any(word in text for word in ["hi", "hello", "hey"]):
        return (
            "Hello 👋 I’m your healthcare assistant.\n"
            "Tell me your symptoms and I’ll help with a possible diagnosis."
        )

    if "how are you" in text:
        return "I’m here to help 😊 Please tell me your health concern."

    # ================= EMERGENCY =================
    if "chest pain" in text or "breathing problem" in text or "shortness of breath" in text:
        return (
            "⚠️ Possible Condition: Medical emergency (heart or lung related).\n"
            "❗ Please seek immediate medical attention or go to the nearest hospital."
        )

    if "stroke" in text or "face drooping" in text or "speech problem" in text:
        return (
            "⚠️ Possible Condition: Stroke warning.\n"
            "❗ Emergency care required immediately."
        )

    # ================= FEVER & INFECTIONS =================
    if "fever" in text:
        if "joint pain" in text:
            return (
                "🩺 Possible Diagnosis: Viral fever (Dengue suspected).\n"
                "📌 Symptoms: Fever with joint pain.\n"
                "⚠️ Advice:\n"
                "• Avoid painkillers like ibuprofen\n"
                "• Drink plenty of fluids\n"
                "• Blood test recommended"
            )
        return (
            "🩺 Possible Diagnosis: Viral or bacterial infection.\n"
            "📌 Advice:\n"
            "• Take rest\n"
            "• Drink fluids\n"
            "• Consult doctor if fever lasts more than 2 days"
        )

    # ================= COLD & COUGH =================
    if "cold" in text or "cough" in text:
        return (
            "🩺 Possible Diagnosis: Common cold or respiratory infection.\n"
            "📌 Advice:\n"
            "• Steam inhalation\n"
            "• Warm fluids\n"
            "• Adequate rest"
        )

    # ================= HEADACHE & NEURO =================
    if "headache" in text:
        if "light" in text or "migraine" in text:
            return (
                "🩺 Possible Diagnosis: Migraine.\n"
                "📌 Advice:\n"
                "• Rest in dark room\n"
                "• Avoid loud noise\n"
                "• Consult doctor if frequent"
            )
        return (
            "🩺 Possible Diagnosis: Tension headache or dehydration.\n"
            "📌 Advice:\n"
            "• Drink water\n"
            "• Reduce screen time\n"
            "• Take rest"
        )

    # ================= DIGESTIVE =================
    if "stomach" in text or "abdominal pain" in text:
        return (
            "🩺 Possible Diagnosis: Indigestion or gastric infection.\n"
            "📌 Advice:\n"
            "• Avoid oily and spicy food\n"
            "• Eat light meals\n"
            "• Drink warm water"
        )

    if "vomiting" in text or "diarrhea" in text:
        return (
            "🩺 Possible Diagnosis: Food poisoning.\n"
            "📌 Advice:\n"
            "• Oral rehydration solution\n"
            "• Avoid outside food\n"
            "• Doctor visit if dehydration occurs"
        )

    # ================= HEART & BLOOD =================
    if "blood pressure" in text or "bp" in text:
        return (
            "🩺 Possible Diagnosis: Hypertension.\n"
            "📌 Advice:\n"
            "• Reduce salt intake\n"
            "• Exercise regularly\n"
            "• Monitor BP frequently"
        )

    if "anemia" in text or "weakness" in text:
        return (
            "🩺 Possible Diagnosis: Anemia.\n"
            "📌 Advice:\n"
            "• Iron-rich foods (spinach, dates)\n"
            "• Blood test recommended"
        )

    # ================= DIABETES =================
    if "diabetes" in text or "sugar" in text:
        return (
            "🩺 Possible Diagnosis: Diabetes mellitus.\n"
            "📌 Advice:\n"
            "• Monitor blood sugar levels\n"
            "• Healthy diet\n"
            "• Daily exercise\n"
            "• Doctor consultation required"
        )

    # ================= MENTAL HEALTH =================
    if "stress" in text or "anxiety" in text:
        return (
            "🩺 Possible Diagnosis: Stress or anxiety disorder.\n"
            "📌 Advice:\n"
            "• Deep breathing exercises\n"
            "• Proper sleep\n"
            "• Consult mental health professional"
        )

    if "depression" in text:
        return (
            "🩺 Possible Diagnosis: Depression.\n"
            "📌 Advice:\n"
            "• Talk to trusted person\n"
            "• Maintain routine\n"
            "• Professional help recommended"
        )

    # ================= WOMEN'S HEALTH =================
    if "pregnant" in text or "pregnancy" in text:
        return (
            "🩺 Possible Condition: Pregnancy-related care.\n"
            "📌 Advice:\n"
            "• Regular antenatal checkups\n"
            "• Nutritious diet\n"
            "• Follow doctor’s advice"
        )

    if "pcos" in text or "irregular periods" in text:
        return (
            "🩺 Possible Diagnosis: PCOS.\n"
            "📌 Advice:\n"
            "• Healthy lifestyle\n"
            "• Exercise\n"
            "• Gynecologist consultation"
        )

    # ================= SKIN & ALLERGY =================
    if "allergy" in text or "rash" in text:
        return (
            "🩺 Possible Diagnosis: Allergic reaction.\n"
            "📌 Advice:\n"
            "• Avoid allergen\n"
            "• Use soothing creams\n"
            "• Doctor visit if swelling occurs"
        )

    # ================= DEFAULT =================
    return (
        "🩺 I provide possible diagnoses based on symptoms.\n"
        "Please describe your symptoms clearly.\n"
        "⚠️ This is not a final diagnosis. Always consult a certified doctor."
    )

# ---------------- DATABASE FUNCTIONS ----------------
def save_chat(user_msg, bot_reply):
    conn = sqlite3.connect("healthcare.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_history (user_message, bot_reply) VALUES (?, ?)",
        (user_msg, bot_reply)
    )
    conn.commit()
    conn.close()

def save_prescription(text):
    conn = sqlite3.connect("healthcare.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO prescriptions (extracted_text) VALUES (?)",
        (text,)
    )
    conn.commit()
    conn.close()

# ---------------- ROUTES ----------------
@app.route("/")
def home():
    return "Healthcare Chatbot Backend Running ✅"

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_msg = data.get("message", "")
    reply = medical_bot(user_msg)
    save_chat(user_msg, reply)
    return jsonify({"reply": reply})

@app.route("/ocr", methods=["POST"])
def ocr():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    image = request.files["image"]
    image_path = os.path.join(UPLOAD_FOLDER, image.filename)
    image.save(image_path)

    text = pytesseract.image_to_string(Image.open(image_path))
    save_prescription(text)

    return jsonify({"text": text})

@app.route("/history")
def history():
    conn = sqlite3.connect("healthcare.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM chat_history")
    data = cursor.fetchall()
    conn.close()
    return jsonify(data)

if __name__ == "__main__":
    app.run(debug=True)
