
import os, random, sqlite3
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "ai_secret"

DB="students.db"

def init_db():
    conn=sqlite3.connect(DB)
    c=conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS scores(id TEXT, score INTEGER)")
    conn.commit()
    conn.close()

def generate_questions(student):
    questions=[
    "What is the capital of India?","Who discovered gravity?",
    "Which planet is called the Red Planet?","What is H2O?",
    "Who invented the telephone?","Largest ocean on Earth?",
    "Square root of 144?","Who wrote the national anthem of India?",
    "Which gas do plants use?","Fastest land animal?",
    "Largest continent?","Which country invented paper?",
    "What is the boiling point of water?","Who discovered penicillin?",
    "Tallest mountain?"
    ]
    qs=questions*5
    random.seed(student+str(random.random()))
    random.shuffle(qs)
    return qs[:50]

def predict(score):
    if score>40: return "Software Engineer / Scientist"
    if score>30: return "Teacher / Analyst"
    if score>20: return "Designer / Creative Professional"
    return "Explore multiple career paths"

@app.route("/",methods=["GET","POST"])
def index():
    if request.method=="POST":
        sid=request.form["sid"]
        session["sid"]=sid
        session["questions"]=generate_questions(sid)
        return redirect("/quiz")
    return render_template("index.html")

@app.route("/quiz",methods=["GET","POST"])
def quiz():
    qs=session.get("questions",[])
    if request.method=="POST":
        score=0
        for i in range(len(qs)):
            if request.form.get(f"q{i}"):
                score+=1
        career=predict(score)

        conn=sqlite3.connect(DB)
        c=conn.cursor()
        c.execute("INSERT INTO scores VALUES(?,?)",(session["sid"],score))
        conn.commit()
        conn.close()

        return render_template("result.html",score=score,career=career)
    return render_template("quiz.html",questions=qs)

@app.route("/leaderboard")
def leaderboard():
    conn=sqlite3.connect(DB)
    c=conn.cursor()
    c.execute("SELECT id,score FROM scores ORDER BY score DESC LIMIT 5")
    rows=c.fetchall()
    conn.close()
    return render_template("leaderboard.html",rows=rows)

if __name__=="__main__":
    init_db()
    port=int(os.environ.get("PORT",5000))
    app.run(host="0.0.0.0",port=port)
