from flask import Flask, render_template, request
import os
import sqlite3
from PyPDF2 import PdfReader

app = Flask(__name__)

# Upload Folder
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Create uploads folder automatically
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Create Database
def init_db():

    conn = sqlite3.connect('resumes.db')

    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            skills TEXT,
            score INTEGER
        )
    ''')

    conn.commit()
    conn.close()

# Run database function
init_db()

# Extract Text From PDF
def extract_text_from_pdf(pdf_path):

    text = ""

    reader = PdfReader(pdf_path)

    for page in reader.pages:
        text += page.extract_text()

    return text

# Extract Skills
def extract_skills(text):

    skills_list = [
        "python",
        "flask",
        "django",
        "sql",
        "html",
        "css",
        "javascript",
        "react",
        "machine learning",
        "api"
    ]

    found_skills = []

    for skill in skills_list:

        if skill.lower() in text.lower():
            found_skills.append(skill)

    return found_skills

# Calculate Resume Score
def calculate_score(skills):

    return len(skills) * 10

# Home Page
@app.route('/')
def index():

    conn = sqlite3.connect('resumes.db')

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM resumes")

    resumes = cursor.fetchall()

    conn.close()

    return render_template(
        'index.html',
        resumes=resumes
    )

# Upload Resume
@app.route('/upload', methods=['GET', 'POST'])
def upload_resume():

    if request.method == 'POST':

        # Get Name
        name = request.form['name']

        # Get Uploaded File
        file = request.files['resume']

        # Save File
        filepath = os.path.join(
            app.config['UPLOAD_FOLDER'],
            file.filename
        )

        file.save(filepath)

        # Extract PDF Text
        text = extract_text_from_pdf(filepath)

        # Extract Skills
        skills = extract_skills(text)

        # Calculate Score
        score = calculate_score(skills)

        # Save To Database
        conn = sqlite3.connect('resumes.db')

        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO resumes (name, skills, score)
            VALUES (?, ?, ?)
        ''', (
            name,
            ", ".join(skills),
            score
        ))

        conn.commit()
        conn.close()

        # Show Result Page
        return render_template(
            'result.html',
            name=name,
            skills=skills,
            score=score
        )

    return render_template('upload.html')

# Run Flask App
if __name__ == '__main__':
    app.run(debug=True)