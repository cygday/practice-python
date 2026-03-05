#from flask import Flask, request
#import datetime

#app = Flask(__name__)

#@app.route("/")
#def home():
#    return "hello user reverse proxy working!"

#@app.route("/practice")
#def practice():
#    return f"your ip: {request.remote_addr}"

#@app.route("/time")
#def time():
#    return str(datetime.datetime.now())

#if __name__ == "__main__":
#    app.run(host="0.0.0.0", port=5000)

#################################################################


#python app for learning like in learnpython.org

from flask import Flask, request, render_template_string, jsonify
import sys, io, json, re, math, datetime

app = Flask(__name__)

# Comprehensive Lesson Data
LESSONS = {
    "variables": {
        "title": "1. Variables & Formatting",
        "content": "Use f-strings for formatting: f'Hello {name}'",
        "exercise": "name = 'Python'\nprint(f'Welcome to {name}!')",
        "quiz": {"q": "How do you start an f-string?", "opts": ["f''", "s''", "format()", "print()"], "a": "f''"},
        "next": "lists"
    },
    "lists": {
        "title": "2. Lists & Tuples",
        "content": "Lists [] are mutable; Tuples () are immutable (can't change).",
        "exercise": "my_list = [1, 2, 3]\nmy_tuple = (4, 5, 6)\nprint(f'List: {my_list}, Tuple: {my_tuple}')",
        "quiz": {"q": "Which uses square brackets?", "opts": ["List", "Tuple", "Set", "Dict"], "a": "List"},
        "next": "sets"
    },
    "sets": {
        "title": "3. Sets & Dictionaries",
        "content": "Sets {} are unique items. Dicts {k:v} are key-value pairs.",
        "exercise": "my_set = {1, 2, 2, 3}\nmy_dict = {'key': 'value'}\nprint(f'Set: {my_set}')",
        "quiz": {"q": "Do sets allow duplicates?", "opts": ["Yes", "No"], "a": "No"},
        "next": "logic"
    },
    "logic": {
        "title": "4. Match & Conditionals",
        "content": "Python 3.10+ uses 'match' for structural pattern matching.",
        "exercise": "status = 200\nmatch status:\n    case 200: print('OK')\n    case 404: print('Not Found')",
        "quiz": {"q": "Keyword for multi-case logic?", "opts": ["switch", "match", "select", "check"], "a": "match"},
        "next": "loops"
    },
    "loops": {
        "title": "5. Loops & Iterators",
        "content": "Use 'range(start, stop)' to control loop frequency.",
        "exercise": "for i in range(2, 5):\n    print(i)",
        "quiz": {"q": "What does range(3) produce?", "opts": ["1,2,3", "0,1,2", "0,1,2,3", "1,2"], "a": "0,1,2"},
        "next": "functions"
    },
    "functions": {
        "title": "6. Functions & Modules",
        "content": "Define with 'def'. Import others with 'import'.",
        "exercise": "def greet(n):\n    return f'Hi {n}'\nprint(greet('User'))",
        "quiz": {"q": "Keyword to create a function?", "opts": ["func", "define", "def", "function"], "a": "def"},
        "next": "advanced"
    },
    "advanced": {
        "title": "7. Math, JSON & Regex",
        "content": "Standard libraries handle complex tasks.",
        "exercise": "import math, json, re\nprint(math.sqrt(16))\nprint(json.dumps({'a': 1}))",
        "quiz": {"q": "Library for Regular Expressions?", "opts": ["regex", "re", "search", "match"], "a": "re"},
        "next": "errors"
    },
    "errors": {
        "title": "8. Try/Except & None",
        "content": "Handle errors gracefully. 'None' represents nothing.",
        "exercise": "try:\n    x = 1 / 0\nexcept ZeroDivisionError:\n    x = None\nprint(f'Value: {x}')",
        "quiz": {"q": "Which catches errors?", "opts": ["catch", "error", "except", "stop"], "a": "except"},
        "next": "env"
    },
    "env": {
        "title": "9. Pip & Venv",
        "content": "Use 'pip install' for packages and 'venv' for isolation.",
        "exercise": "# In terminal:\n# python -m venv myenv\n# pip install requests\nprint('Virtual envs keep projects clean!')",
        "quiz": {"q": "Command to install packages?", "opts": ["get", "pip", "pkg", "install"], "a": "pip"},
        "next": "variables"
    }
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: -apple-system, sans-serif; padding: 15px; background: #f8f9fa; color: #333; }
        .nav-header { background: #212529; color: white; padding: 15px; margin: -15px -15px 20px -15px; }
        select { width: 100%; padding: 10px; border-radius: 5px; margin-top: 10px; }
        .card { background: white; padding: 20px; border-radius: 15px; margin-bottom: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
        textarea { width: 100%; font-family: 'Courier New', monospace; border: 1px solid #ddd; padding: 12px; border-radius: 8px; box-sizing: border-box; background: #fafafa; }
        .btn-run { background: #007bff; color: white; border: none; padding: 15px; border-radius: 8px; width: 100%; font-weight: bold; font-size: 16px; margin: 10px 0; }
        .btn-next { background: #6f42c1; color: white; text-decoration: none; display: block; text-align: center; padding: 15px; border-radius: 8px; font-weight: bold; }
        #output { background: #1e1e1e; color: #4af626; padding: 15px; border-radius: 8px; min-height: 40px; font-family: monospace; overflow-x: auto; font-size: 14px; }
        .quiz-opt { padding: 15px; background: #f1f3f5; border-radius: 10px; margin: 10px 0; cursor: pointer; border: 2px solid transparent; transition: 0.2s; }
        .quiz-opt:active { background: #e9ecef; }
    </style>
</head>
<body>
    <div class="nav-header">
        <strong>Python Mobile Pro</strong>
        <select onchange="window.location.href='/lesson/'+this.value">
            {% for key, l in all_lessons.items() %}
            <option value="{{ key }}" {% if key == current_key %}selected{% endif %}>{{ l.title }}</option>
            {% endfor %}
        </select>
    </div>

    <div class="card">
        <h2>{{ lesson.title }}</h2>
        <p>{{ lesson.content }}</p>
    </div>

    <div class="card">
        <h3>Editor</h3>
        <textarea id="code" rows="6">{{ lesson.exercise }}</textarea>
        <button class="btn-run" onclick="runCode()">▶ Run Code</button>
        <pre id="output">Output...</pre>
    </div>

    <div class="card">
        <h3>Quick Quiz</h3>
        <p><strong>{{ lesson.quiz.q }}</strong></p>
        {% for opt in lesson.quiz.opts %}
        <div class="quiz-opt" onclick="checkQuiz(this, '{{ opt }}')">{{ opt }}</div>
        {% endfor %}
    </div>

    {% if lesson.next %}
    <a href="/lesson/{{ lesson.next }}" class="btn-next">Next Lesson: {{ all_lessons[lesson.next].title }} →</a>
    {% endif %}

    <script>
        async function runCode() {
            const out = document.getElementById('output');
            out.innerText = "Running...";
            const res = await fetch('/execute', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({code: document.getElementById('code').value})
            });
            const data = await res.json();
            out.innerText = data.output;
        }

        function checkQuiz(el, choice) {
            const isCorrect = choice === "{{ lesson.quiz.a }}";
            el.style.borderColor = isCorrect ? "#28a745" : "#dc3545";
            el.style.background = isCorrect ? "#d4edda" : "#f8d7da";
            if(isCorrect) alert("Nailed it! 🐍");
        }
    </script>
</body>
</html>
"""

@app.route("/")
@app.route("/lesson/<name>")
def show_lesson(name="variables"):
    lesson = LESSONS.get(name, LESSONS["variables"])
    return render_template_string(HTML_TEMPLATE, lesson=lesson, current_key=name, all_lessons=LESSONS)

@app.route("/execute", methods=["POST"])
def execute():
    code = request.json.get("code", "")
    # Safety: Restricted globals for math/json/re availability in exercise
    safe_globals = {"math": math, "json": json, "re": re, "datetime": datetime, "print": print}
    old_stdout, new_stdout = sys.stdout, io.StringIO()
    sys.stdout = new_stdout
    try:
        exec(code, safe_globals)
        output = new_stdout.getvalue()
    except Exception as e:
        output = f"Error: {e}"
    finally:
        sys.stdout = old_stdout
    return jsonify({"output": output or "Success (No output)"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


