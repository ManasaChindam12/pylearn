
from flask import (
    Flask, render_template, request, abort, redirect,
    url_for, session, flash, Response
)
import os
import sqlite3
import xml.etree.ElementTree as ET
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)

# Database configuration
DATABASE = "pylearn.db"

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "development-key-change-before-deployment"
)

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            lesson_id INTEGER NOT NULL,
            completed INTEGER DEFAULT 0,
            UNIQUE(student_id, lesson_id)
        )
    """)

    conn.commit()
    conn.close()


# Student login protection
def student_required(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if "student_id" not in session:
            flash("Please login first.")
            return redirect(url_for("student_login"))
        return route(*args, **kwargs)
    return wrapper


# Admin login protection
def admin_required(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Admin login required.")
            return redirect(url_for("admin_login"))
        return route(*args, **kwargs)
    return wrapper


# Languages
LANGUAGES = {
    "en": {
        "site_title": "PyLearn",
        "tagline": "Learn Python in your language",
        "course_title": "Python Complete Course",
        "course_intro": "Learn Python from beginner to advanced with examples and practice.",
        "lessons_title": "Your learning path",
        "lesson_label": "Lesson",
        "back": "Back to lessons",
        "example": "Example code",
        "output": "Output",
        "explanation": "Explanation",
        "quiz_title": "Quick check",
        "home": "Home",
        "start": "Open lesson",
        "footer": "Keep learning, one small step at a time.",
        "correct": "Correct answer!",
        "wrong": "Try again!",
    },
    "te": {
        "site_title": "పైలెర్న్",
        "tagline": "మీ భాషలో పైథాన్ నేర్చుకోండి",
        "course_title": "పైథాన్ పూర్తి కోర్సు",
        "course_intro": "ప్రారంభం నుంచి అడ్వాన్స్ స్థాయి వరకు పైథాన్ నేర్చుకోండి.",
        "lessons_title": "మీ అభ్యాస మార్గం",
        "lesson_label": "పాఠం",
        "back": "పాఠాలకు తిరిగి వెళ్లండి",
        "example": "ఉదాహరణ కోడ్",
        "output": "అవుట్‌పుట్",
        "explanation": "వివరణ",
        "quiz_title": "చిన్న పరీక్ష",
        "home": "హోమ్",
        "start": "పాఠం తెరవండి",
        "footer": "ప్రతి రోజు కొంచెం నేర్చుకోండి.",
        "correct": "సరైన సమాధానం!",
        "wrong": "మళ్లీ ప్రయత్నించండి!",
    },
    "hi": {
        "site_title": "पाइलर्न",
        "tagline": "अपनी भाषा में Python सीखें",
        "course_title": "Python का पूरा कोर्स",
        "course_intro": "शुरुआत से एडवांस स्तर तक Python सीखें।",
        "lessons_title": "आपकी सीखने की यात्रा",
        "lesson_label": "पाठ",
        "back": "पाठों पर वापस जाएँ",
        "example": "कोड का उदाहरण",
        "output": "आउटपुट",
        "explanation": "समझिए",
        "quiz_title": "छोटी परीक्षा",
        "home": "होम",
        "start": "पाठ खोलें",
        "footer": "हर दिन थोड़ा सीखें।",
        "correct": "सही जवाब!",
        "wrong": "फिर से कोशिश करें!",
    }
}


# Lesson topics
TOPICS = [
    ("Introduction to Python", "Python introduction", "Python का परिचय"),
    ("Installing Python", "పైథాన్ ఇన్‌స్టాలేషన్", "Python इंस्टॉल करना"),
    ("Python Syntax", "పైథాన్ సింటాక్స్", "Python सिंटैक्स"),
    ("Variables", "వేరియబుల్స్", "Variables"),
    ("Data Types", "డేటా రకాలు", "Data Types"),
    ("Operators", "ఆపరేటర్లు", "Operators"),
    ("Input and Output", "ఇన్‌పుట్ మరియు అవుట్‌పుట్", "Input और Output"),
    ("If, Elif and Else", "If, Elif మరియు Else", "If, Elif और Else"),
    ("For Loop", "For లూప్", "For Loop"),
    ("While Loop", "While లూప్", "While Loop"),
    ("Strings", "స్ట్రింగ్స్", "Strings"),
    ("Lists", "లిస్టులు", "Lists"),
    ("Tuples", "టపుల్స్", "Tuples"),
    ("Sets", "సెట్స్", "Sets"),
    ("Dictionaries", "డిక్షనరీలు", "Dictionaries"),
    ("Functions", "ఫంక్షన్లు", "Functions"),
    ("Modules", "మాడ్యూల్స్", "Modules"),
    ("File Handling", "ఫైల్ హ్యాండ్లింగ్", "File Handling"),
    ("Exception Handling", "ఎక్సెప్షన్ హ్యాండ్లింగ్", "Exception Handling"),
    ("Object Oriented Programming", "ఆబ్జెక్ట్ ఓరియెంటెడ్ ప్రోగ్రామింగ్", "Object Oriented Programming"),
    ("Classes and Objects", "క్లాసులు మరియు ఆబ్జెక్టులు", "Classes और Objects"),
    ("Inheritance", "ఇన్‌హెరిటెన్స్", "Inheritance"),
    ("Calculator Project", "క్యాలిక్యులేటర్ ప్రాజెక్ట్", "Calculator Project"),
    ("Number Guessing Game", "నంబర్ గెస్సింగ్ గేమ్", "Number Guessing Game"),
    ("Quiz Application", "క్విజ్ అప్లికేషన్", "Quiz Application"),
]


LEVELS = {
    "en": ["Python Basics", "Programming Fundamentals", "Data Structures", "Advanced Python", "Mini Projects"],
    "te": ["పైథాన్ బేసిక్స్", "ప్రోగ్రామింగ్ ఫండమెంటల్స్", "డేటా స్ట్రక్చర్స్", "అడ్వాన్స్ పైథాన్", "చిన్న ప్రాజెక్టులు"],
    "hi": ["Python की बुनियादी बातें", "प्रोग्रामिंग के मूल सिद्धांत", "Data Structures", "Advanced Python", "छोटे प्रोजेक्ट"],
}


EXAMPLES = [
    'print("Hello, World!")',
    'print("Install Python and check its version")',
    'print("Python syntax is simple")',
    'name = "Manasa"\nprint(name)',
    'age = 20\nprint(type(age))',
    'a = 10\nb = 5\nprint(a + b)',
    'name = input("Enter your name: ")\nprint("Hello", name)',
    'age = 18\nif age >= 18:\n    print("Eligible")\nelse:\n    print("Not eligible")',
    'for i in range(1, 6):\n    print(i)',
    'i = 1\nwhile i <= 5:\n    print(i)\n    i += 1',
    'message = "Hello Python"\nprint(message.upper())',
    'fruits = ["Apple", "Mango"]\nprint(fruits)',
    'numbers = (10, 20, 30)\nprint(numbers)',
    'items = {1, 2, 3}\nprint(items)',
    'student = {"name": "Ravi", "age": 20}\nprint(student["name"])',
    'def greet():\n    print("Welcome to Python")\ngreet()',
    'import math\nprint(math.sqrt(25))',
    'with open("sample.txt", "w") as file:\n    file.write("Hello")',
    'try:\n    print(10 / 0)\nexcept ZeroDivisionError:\n    print("Cannot divide by zero")',
    'class Student:\n    pass',
    'class Student:\n    def __init__(self, name):\n        self.name = name\n\ns = Student("Ravi")\nprint(s.name)',
    'class Animal:\n    def speak(self):\n        print("Animal sound")',
    'a = 10\nb = 5\nprint("Sum:", a + b)',
    'secret = 7\nguess = int(input("Guess: "))\nprint(guess == secret)',
    'questions = ["What is 2 + 2?"]\nprint(questions[0])',
]


OUTPUTS = [
    "Hello, World!",
    "Python installation checked.",
    "Python syntax is simple",
    "Manasa",
    "<class 'int'>",
    "15",
    "Enter your name: Manasa\nHello Manasa",
    "Eligible",
    "1\n2\n3\n4\n5",
    "1\n2\n3\n4\n5",
    "HELLO PYTHON",
    "['Apple', 'Mango']",
    "(10, 20, 30)",
    "{1, 2, 3}",
    "Ravi",
    "Welcome to Python",
    "5.0",
    "File created and text saved.",
    "Cannot divide by zero",
    "Student class created.",
    "Ravi",
    "Animal sound",
    "Sum: 15",
    "True or False depending on the guess",
    "What is 2 + 2?",
]


EXPLANATIONS = {
    "en": [
        "Python is a beginner-friendly programming language used in web development, automation, data science and AI.",
        "Install Python from python.org. You can write code using IDLE or VS Code.",
        "Syntax means the rules for writing a program. Python uses indentation to organize code.",
        "A variable stores a value. For example, name = 'Manasa' stores text.",
        "Data types describe values. Common types include int, float, str and bool.",
        "Operators perform calculations and comparisons, such as +, -, *, / and ==.",
        "input() collects information from the user. print() displays information.",
        "Conditions allow a program to make decisions based on True or False.",
        "A for loop repeats a block of code for each item in a sequence.",
        "A while loop repeats code while its condition remains True.",
        "Strings are sequences of characters. Python provides methods to work with text.",
        "Lists store multiple values in one variable. Lists can be changed.",
        "Tuples store multiple values and cannot be changed after creation.",
        "Sets store unique values and do not keep duplicate items.",
        "Dictionaries store information in key-value pairs.",
        "Functions are reusable blocks of code created using the def keyword.",
        "Modules are Python files containing reusable code. import brings them into your program.",
        "File handling lets Python create, read and write files.",
        "Exception handling uses try and except to handle errors safely.",
        "Object-oriented programming organizes code using classes and objects.",
        "A class is a blueprint. An object is an instance created from a class.",
        "Inheritance allows one class to reuse features of another class.",
        "This mini project adds two numbers using Python.",
        "This project asks the user to guess a secret number.",
        "A quiz application displays questions and checks answers."
    ],
    "te": [
        "పైథాన్ సులభంగా నేర్చుకోగల ప్రోగ్రామింగ్ భాష. వెబ్ డెవలప్‌మెంట్, ఆటోమేషన్, డేటా సైన్స్ మరియు AIలో ఉపయోగిస్తారు.",
        "python.org నుండి పైథాన్ ఇన్‌స్టాల్ చేయండి. IDLE లేదా VS Codeలో కోడ్ రాయవచ్చు.",
        "ప్రోగ్రామ్ రాయడానికి పాటించాల్సిన నియమాలను సింటాక్స్ అంటారు. పైథాన్‌లో ఇండెంటేషన్ ముఖ్యం.",
        "వేరియబుల్ ఒక విలువను నిల్వ చేస్తుంది. ఉదాహరణకు name = 'Manasa'.",
        "డేటా రకాలు విలువల స్వభావాన్ని తెలియజేస్తాయి. int, float, str, bool సాధారణ రకాలు.",
        "+, -, *, / వంటి ఆపరేటర్లు లెక్కలు మరియు పోలికలు చేస్తాయి.",
        "input() యూజర్ నుండి విలువ తీసుకుంటుంది. print() ఫలితాన్ని చూపిస్తుంది.",
        "షరతుల ఆధారంగా ప్రోగ్రామ్ నిర్ణయాలు తీసుకోవడానికి if ఉపయోగిస్తారు.",
        "for లూప్ ఒక సీక్వెన్స్‌లోని అంశాలపై కోడ్‌ను మళ్లీ అమలు చేస్తుంది.",
        "షరతు Trueగా ఉన్నంత వరకు while లూప్ కోడ్‌ను అమలు చేస్తుంది.",
        "స్ట్రింగ్ అనేది అక్షరాల సమూహం. టెక్స్ట్‌తో పని చేయడానికి ఉపయోగిస్తారు.",
        "లిస్ట్ ఒక వేరియబుల్‌లో అనేక విలువలను నిల్వ చేస్తుంది. మార్చవచ్చు.",
        "టపుల్ అనేక విలువలను నిల్వ చేస్తుంది. సృష్టించిన తర్వాత మార్చలేము.",
        "సెట్‌లో ఒకే విలువ రెండుసార్లు ఉండదు.",
        "డిక్షనరీలో key మరియు value రూపంలో సమాచారం నిల్వ ఉంటుంది.",
        "def ఉపయోగించి ఫంక్షన్ తయారు చేస్తారు. అవసరమైనప్పుడు మళ్లీ ఉపయోగించవచ్చు.",
        "మాడ్యూల్స్‌లో తిరిగి ఉపయోగించగల కోడ్ ఉంటుంది. import ద్వారా వాటిని ఉపయోగిస్తాం.",
        "ఫైల్ హ్యాండ్లింగ్ ద్వారా ఫైళ్లను సృష్టించవచ్చు, చదవవచ్చు మరియు రాయవచ్చు.",
        "try మరియు except ఉపయోగించి ప్రోగ్రామ్‌లో వచ్చే తప్పులను నిర్వహించవచ్చు.",
        "క్లాసులు మరియు ఆబ్జెక్టుల ఆధారంగా కోడ్‌ను రూపొందించే పద్ధతిని OOP అంటారు.",
        "క్లాస్ అనేది బ్లూప్రింట్. ఆ క్లాస్ నుండి తయారైనదే ఆబ్జెక్ట్.",
        "ఒక క్లాస్ మరొక క్లాస్ లక్షణాలను పొందడాన్ని ఇన్‌హెరిటెన్స్ అంటారు.",
        "ఈ చిన్న ప్రాజెక్ట్ పైథాన్‌తో రెండు సంఖ్యలను కలుపుతుంది.",
        "ఈ ప్రాజెక్ట్‌లో యూజర్ ఒక రహస్య సంఖ్యను ఊహించాలి.",
        "క్విజ్ అప్లికేషన్ ప్రశ్నలను చూపించి సమాధానాలను తనిఖీ చేస్తుంది."
    ],
    "hi": [
        "Python एक आसान प्रोग्रामिंग भाषा है। इसका उपयोग वेब डेवलपमेंट, ऑटोमेशन, डेटा साइंस और AI में होता है।",
        "python.org से Python इंस्टॉल करें। आप IDLE या VS Code में कोड लिख सकते हैं।",
        "प्रोग्राम लिखने के नियमों को सिंटैक्स कहते हैं। Python में इंडेंटेशन महत्वपूर्ण है।",
        "Variable किसी मान को स्टोर करता है। उदाहरण: name = 'Manasa'.",
        "Data types मान का प्रकार बताते हैं। int, float, str और bool सामान्य प्रकार हैं।",
        "+, -, *, / जैसे ऑपरेटर गणना और तुलना करते हैं।",
        "input() उपयोगकर्ता से जानकारी लेता है और print() उसे दिखाता है।",
        "Conditions की मदद से प्रोग्राम निर्णय लेता है।",
        "for loop किसी sequence के प्रत्येक item के लिए कोड दोहराता है।",
        "while loop तब तक चलता है जब तक उसकी condition True रहती है।",
        "String अक्षरों का समूह है। इसका उपयोग टेक्स्ट के साथ काम करने में होता है।",
        "List एक variable में कई मान रखती है और बदली जा सकती है।",
        "Tuple कई मान रखता है लेकिन बनने के बाद बदला नहीं जा सकता।",
        "Set में duplicate मान नहीं होते।",
        "Dictionary जानकारी को key-value जोड़ों में रखती है।",
        "def keyword से function बनाया जाता है। इसे बार-बार उपयोग कर सकते हैं।",
        "Modules में दोबारा उपयोग होने वाला कोड होता है। import से उन्हें उपयोग करते हैं।",
        "File handling से फाइल बनाई, पढ़ी और लिखी जा सकती है।",
        "try और except से प्रोग्राम की errors संभाली जाती हैं।",
        "OOP में कोड को classes और objects के आधार पर व्यवस्थित किया जाता है।",
        "Class एक blueprint है और object उसका instance है।",
        "Inheritance में एक class दूसरी class की विशेषताएँ प्राप्त करती है।",
        "यह छोटा प्रोजेक्ट Python से दो संख्याएँ जोड़ता है।",
        "इस प्रोजेक्ट में उपयोगकर्ता को एक छिपी हुई संख्या का अनुमान लगाना है।",
        "Quiz application प्रश्न दिखाता है और उत्तर जाँचता है।"
    ]
}


def get_lesson_content(lesson_id, lang):
    index = lesson_id - 1
    title = TOPICS[index][{"en": 0, "te": 1, "hi": 2}[lang]]

    return {
        "id": lesson_id,
        "title": title,
        "description": EXPLANATIONS[lang][index],
        "code": EXAMPLES[index],
        "output_text": OUTPUTS[index],
        "explanation_text": EXPLANATIONS[lang][index],
        "quiz_question": (
            "Which Python keyword defines a function?"
            if lang == "en" else
            "ఫంక్షన్‌ను నిర్వచించడానికి ఏ పదాన్ని ఉపయోగిస్తారు?"
            if lang == "te" else
            "Function बनाने के लिए कौन-सा keyword उपयोग होता है?"
        ),
        "quiz_options": ["function", "def", "create"],
    }


# Home page
@app.route("/")
def home():
    lang = request.args.get("lang", "en")

    if lang not in LANGUAGES:
        lang = "en"

    data = LANGUAGES[lang].copy()
    data["lessons"] = []

    for level_index in range(5):
        for lesson_id in range(
            level_index * 5 + 1,
            level_index * 5 + 6
        ):
            lesson_data = get_lesson_content(lesson_id, lang)
            lesson_data["level"] = LEVELS[lang][level_index]
            data["lessons"].append(lesson_data)

    return render_template("index.html", data=data, lang=lang)


# Lesson page
@app.route("/lesson/<int:lesson_id>")
def lesson(lesson_id):
    lang = request.args.get("lang", "en")

    if lang not in LANGUAGES or not 1 <= lesson_id <= 25:
        abort(404)

    data = LANGUAGES[lang].copy()
    data["lesson"] = get_lesson_content(lesson_id, lang)

    return render_template(
        "lesson.html",
        data=data,
        lang=lang,
        lesson_id=lesson_id
    )


# Google Sitemap
@app.route("/sitemap.xml")
def sitemap():
    base_url = "https://pylearn-wje2.onrender.com"

    urls = [base_url + "/"]

    for lang in ["en", "te", "hi"]:
        urls.append(f"{base_url}/?lang={lang}")

        for lesson_id in range(1, 26):
            urls.append(
                f"{base_url}/lesson/{lesson_id}?lang={lang}"
            )

    urlset = ET.Element(
        "urlset",
        xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
    )

    for url in urls:
        url_element = ET.SubElement(urlset, "url")
        ET.SubElement(url_element, "loc").text = url

    xml_content = ET.tostring(
        urlset,
        encoding="utf-8",
        xml_declaration=True
    )

    return Response(xml_content, mimetype="application/xml")


# Robots.txt for Google
@app.route("/robots.txt")
def robots():
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Sitemap: https://pylearn-wje2.onrender.com/sitemap.xml\n"
    )

    return Response(content, mimetype="text/plain")


# Create database tables
init_db()


# Student registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or len(password) < 8:
            flash("Enter all details. Password must be at least 8 characters.")
            return redirect(url_for("register"))

        conn = get_db()

        try:
            conn.execute(
                "INSERT INTO students (username, email, password) VALUES (?, ?, ?)",
                (username, email, generate_password_hash(password))
            )
            conn.commit()
            flash("Registration successful! Please login.")
            return redirect(url_for("student_login"))

        except sqlite3.IntegrityError:
            flash("Username or email already exists.")

        finally:
            conn.close()

    return render_template("register.html")


# Student login
@app.route("/login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db()
        student = conn.execute(
            "SELECT * FROM students WHERE email = ?",
            (email,)
        ).fetchone()
        conn.close()

        if student and check_password_hash(student["password"], password):
            session["student_id"] = student["id"]
            session["student_name"] = student["username"]
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


# Student dashboard
@app.route("/dashboard")
@student_required
def dashboard():
    conn = get_db()

    progress = conn.execute(
        "SELECT lesson_id FROM progress WHERE student_id = ? AND completed = 1",
        (session["student_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        student_name=session["student_name"],
        completed_lessons=len(progress)
    )


# Student logout
@app.route("/logout")
def student_logout():
    session.pop("student_id", None)
    session.pop("student_name", None)
    return redirect("/")


# Admin login
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if (
            username == ADMIN_USERNAME
            and ADMIN_PASSWORD
            and password == ADMIN_PASSWORD
        ):
            session["is_admin"] = True
            return redirect(url_for("admin_dashboard"))

        flash("Invalid admin username or password.")

    return render_template("admin_login.html")


# Admin dashboard
@app.route("/admin")
@admin_required
def admin_dashboard():
    conn = get_db()

    student_count = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    lessons = conn.execute(
        "SELECT id FROM progress GROUP BY lesson_id"
    ).fetchall()

    conn.close()

    return render_template(
        "admin.html",
        student_count=student_count,
        lessons_count=len(lessons)
    )


# Admin logout
@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect("/")


# Mark lesson as completed
@app.route("/complete/<int:lesson_id>", methods=["POST"])
@student_required
def complete_lesson(lesson_id):
    if lesson_id < 1 or lesson_id > len(TOPICS):
        abort(404)

    conn = get_db()

    conn.execute("""
        INSERT INTO progress (student_id, lesson_id, completed)
        VALUES (?, ?, 1)
        ON CONFLICT(student_id, lesson_id)
        DO UPDATE SET completed = 1
    """, (session["student_id"], lesson_id))

    conn.commit()
    conn.close()

    flash("Lesson completed successfully!")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
