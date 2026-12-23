from flask import Flask, render_template, request, abort

app = Flask(__name__)

LESSONS = {
    "en": {
        "site_title": "PyLearn",
        "tagline": "Learn Python in your language",
        "choose_language": "Choose your language",
        "course_title": "Python for Beginners",
        "course_intro": "Start from zero and learn Python step by step.",
        "lessons_title": "Your learning path",
        "lessons": [
            {"id": 1, "title": "Introduction to Python", "description": "What Python is and where it is used."},
            {"id": 2, "title": "Variables and data types", "description": "Store text, numbers and other values."},
            {"id": 3, "title": "Input and output", "description": "Take input and display results."},
            {"id": 4, "title": "If and else", "description": "Make decisions in your programs."},
            {"id": 5, "title": "Loops", "description": "Repeat tasks using for and while."},
        ],
        "lesson_label": "Lesson",
        "back": "Back to lessons",
        "example": "Example code",
        "output": "Output",
        "explanation": "Explanation",
        "lesson_text": "Python is a popular, beginner-friendly programming language. It is used for web development, automation, data analysis and artificial intelligence.",
        "explanation_text": "The print() function displays a message on the screen.",
        "quiz_title": "Quick check",
        "quiz_question": "Which Python function displays text on the screen?",
        "quiz_options": ["show()", "print()", "write()"],
        "correct": "Correct! print() displays text.",
        "wrong": "Not quite. The correct answer is print().",
        "home": "Home",
        "start": "Open lesson",
        "footer": "Keep learning, one small step at a time."
    },
    "te": {
        "site_title": "పైలెర్న్",
        "tagline": "మీ భాషలో పైథాన్ నేర్చుకోండి",
        "choose_language": "మీ భాషను ఎంచుకోండి",
        "course_title": "ప్రారంభకుల కోసం పైథాన్",
        "course_intro": "మొదటి నుంచి పైథాన్‌ను దశలవారీగా నేర్చుకోండి.",
        "lessons_title": "మీ అభ్యాస మార్గం",
        "lessons": [
            {"id": 1, "title": "పైథాన్ పరిచయం", "description": "పైథాన్ అంటే ఏమిటి? దాని ఉపయోగాలు ఏమిటి?"},
            {"id": 2, "title": "వేరియబుల్స్ మరియు డేటా రకాలు", "description": "టెక్స్ట్, సంఖ్యలు వంటి విలువలను నిల్వ చేయడం."},
            {"id": 3, "title": "ఇన్‌పుట్ మరియు అవుట్‌పుట్", "description": "విలువలు తీసుకుని ఫలితాలను చూపించడం."},
            {"id": 4, "title": "If మరియు else", "description": "ప్రోగ్రామ్‌లో నిర్ణయాలు తీసుకోవడం."},
            {"id": 5, "title": "లూప్స్", "description": "for మరియు while ఉపయోగించి పనులను మళ్లీ చేయడం."},
        ],
        "lesson_label": "పాఠం",
        "back": "పాఠాలకు తిరిగి వెళ్లండి",
        "example": "ఉదాహరణ కోడ్",
        "output": "అవుట్‌పుట్",
        "explanation": "వివరణ",
        "lesson_text": "పైథాన్ అనేది సులభంగా నేర్చుకోగల ప్రముఖ ప్రోగ్రామింగ్ భాష. వెబ్ డెవలప్‌మెంట్, ఆటోమేషన్, డేటా అనాలిసిస్ మరియు ఆర్టిఫిషియల్ ఇంటెలిజెన్స్‌లో దీనిని ఉపయోగిస్తారు.",
        "explanation_text": "print() ఫంక్షన్ స్క్రీన్‌పై సందేశాన్ని చూపిస్తుంది.",
        "quiz_title": "చిన్న పరీక్ష",
        "quiz_question": "స్క్రీన్‌పై టెక్స్ట్ చూపించడానికి ఏ పైథాన్ ఫంక్షన్ ఉపయోగిస్తారు?",
        "quiz_options": ["show()", "print()", "write()"],
        "correct": "సరైన సమాధానం! print() టెక్స్ట్‌ను చూపిస్తుంది.",
        "wrong": "మళ్లీ ప్రయత్నించండి. సరైన సమాధానం print().",
        "home": "హోమ్",
        "start": "పాఠం తెరవండి",
        "footer": "ప్రతి రోజు కొంచెం నేర్చుకుంటూ ముందుకు సాగండి."
    },
    "hi": {
        "site_title": "पाइलर्न",
        "tagline": "अपनी भाषा में Python सीखें",
        "choose_language": "अपनी भाषा चुनें",
        "course_title": "शुरुआती लोगों के लिए Python",
        "course_intro": "शुरुआत से Python को चरण-दर-चरण सीखें।",
        "lessons_title": "आपकी सीखने की यात्रा",
        "lessons": [
            {"id": 1, "title": "Python का परिचय", "description": "Python क्या है और इसका उपयोग कहाँ होता है।"},
            {"id": 2, "title": "Variables और Data Types", "description": "टेक्स्ट, संख्याएँ और अन्य मान सहेजना।"},
            {"id": 3, "title": "Input और Output", "description": "इनपुट लेना और परिणाम दिखाना।"},
            {"id": 4, "title": "If और else", "description": "प्रोग्राम में निर्णय लेना।"},
            {"id": 5, "title": "Loops", "description": "for और while से काम दोहराना।"},
        ],
        "lesson_label": "पाठ",
        "back": "पाठों पर वापस जाएँ",
        "example": "कोड का उदाहरण",
        "output": "आउटपुट",
        "explanation": "समझिए",
        "lesson_text": "Python एक लोकप्रिय और शुरुआती लोगों के लिए आसान प्रोग्रामिंग भाषा है। इसका उपयोग वेब डेवलपमेंट, ऑटोमेशन, डेटा एनालिसिस और आर्टिफिशियल इंटेलिजेंस में होता है।",
        "explanation_text": "print() फ़ंक्शन स्क्रीन पर संदेश दिखाता है।",
        "quiz_title": "छोटी परीक्षा",
        "quiz_question": "स्क्रीन पर टेक्स्ट दिखाने के लिए कौन-सा Python फ़ंक्शन उपयोग होता है?",
        "quiz_options": ["show()", "print()", "write()"],
        "correct": "सही! print() टेक्स्ट दिखाता है।",
        "wrong": "फिर से कोशिश करें। सही उत्तर print() है।",
        "home": "होम",
        "start": "पाठ खोलें",
        "footer": "हर दिन थोड़ा सीखें और आगे बढ़ें।"
    }
}

@app.route("/")
def home():
    lang = request.args.get("lang", "en")
    if lang not in LESSONS:
        lang = "en"
    return render_template("index.html", data=LESSONS[lang], lang=lang)

@app.route("/lesson/<int:lesson_id>")
def lesson(lesson_id):
    lang = request.args.get("lang", "en")
    if lang not in LESSONS or lesson_id not in range(1, 6):
        abort(404)
    return render_template("lesson.html", data=LESSONS[lang], lang=lang, lesson_id=lesson_id)

if __name__ == "__main__":
    app.run(debug=True)
