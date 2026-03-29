from flask import Flask, request, jsonify
from flask_cors import CORS
import PyPDF2
from openai import OpenAI
import os

# ✅ Correct environment variable
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
app = Flask(__name__)
CORS(app)

# Skills DB
SKILLS_DB = [
    "python", "java", "c", "c++", "sql",
    "html", "css", "javascript", "react", "node.js",
    "django", "flask", "mongodb", "mysql",
    "data structures", "algorithms", "machine learning"
]

# Extract text
def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text() + "\n"
    return text

# Extract skills
def extract_skills(text):
    text = text.lower()
    return [skill for skill in SKILLS_DB if skill in text]

# Compare skills
def compare_skills(resume_skills, jd_text):
    jd_text = jd_text.lower()
    required = [skill for skill in SKILLS_DB if skill in jd_text]

    matched = list(set(resume_skills) & set(required))
    missing = list(set(required) - set(resume_skills))

    score = int((len(matched) / len(required)) * 100) if required else 0

    return matched, missing, score

# 🤖 AI Suggestions (FINAL)
def ai_suggestions(resume_text, jd_text):
    try:
        prompt = f"""
        You are a resume expert.

        Resume:
        {resume_text[:1200]}

        Job Description:
        {jd_text[:800]}

        Provide:
        - Match summary
        - Missing skills
        - 3 improvement suggestions
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            max_tokens=300
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        print("AI ERROR:", e)
        return "⚠️ AI not working. Check API key or logs."

# API
@app.route('/upload', methods=['POST'])
def upload_resume():
    if 'resume' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['resume']
    jd_text = request.form.get("job_description", "")

    try:
        text = extract_text_from_pdf(file)

        if not text.strip():
            return jsonify({"error": "Could not extract text"}), 400

        resume_skills = extract_skills(text)
        matched, missing, score = compare_skills(resume_skills, jd_text)

        # AI call
        ai_result = ai_suggestions(text, jd_text)

        return jsonify({
            "skills": resume_skills,
            "matched": matched,
            "missing": missing,
            "score": score,
            "ai_result": ai_result
        })

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": "Server error"}), 500

@app.route('/')
def home():
    return "Backend running successfully!"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))