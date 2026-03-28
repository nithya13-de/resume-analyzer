from flask import Flask, request, jsonify
from flask_cors import CORS
import PyPDF2

# Skill list (you can expand later)
SKILLS_DB = [
    "python", "java", "c", "c++", "sql",
    "html", "css", "javascript", "react", "node.js",
    "django", "flask", "mongodb", "mysql",
    "data structures", "algorithms", "machine learning"
]

app = Flask(__name__)   # ✅ FIRST create app
CORS(app)               # ✅ THEN apply CORS

def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""

    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text() + "\n"

    return text

def extract_skills(text):
    text = text.lower()
    found_skills = []

    for skill in SKILLS_DB:
        if skill in text:
            found_skills.append(skill)

    return found_skills

def compare_skills(resume_skills, jd_text):
    jd_text = jd_text.lower()

    required_skills = []
    for skill in SKILLS_DB:
        if skill in jd_text:
            required_skills.append(skill)

    matched = list(set(resume_skills) & set(required_skills))
    missing = list(set(required_skills) - set(resume_skills))

    if len(required_skills) == 0:
        score = 0
    else:
        score = int((len(matched) / len(required_skills)) * 100)

    return matched, missing, score

def generate_suggestions(missing_skills):
    suggestions = []

    for skill in missing_skills:
        if skill in ["react", "node.js"]:
            suggestions.append(f"Consider learning {skill} to improve your web development profile.")

        elif skill in ["machine learning"]:
            suggestions.append("Improve your knowledge in Machine Learning by working on projects.")

        elif skill in ["data structures", "algorithms"]:
            suggestions.append("Strengthen your Data Structures and Algorithms for better problem solving.")

        else:
            suggestions.append(f"Adding {skill} to your skillset will increase your chances.")

    return suggestions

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

        suggestions = generate_suggestions(missing)

        return jsonify({
    "content": text[:500],
    "skills": resume_skills,
    "matched": matched,
    "missing": missing,
    "score": score,
    "suggestions": suggestions
})

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": "Server error"}), 500


@app.route('/')
def home():
    return "Backend running successfully!"


import os

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))