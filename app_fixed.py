from flask import Flask, request, session, redirect, url_for, render_template_string, abort
import argparse
from db_setup import connect, init_db

app = Flask(__name__)
app.secret_key = "training-only-secret-change-me"
SHELL = """<!doctype html><html><head><title>LH Digital Student Portal</title>
<style>body{font:16px sans-serif;max-width:850px;margin:35px auto;padding:0 16px}
nav a{margin-right:12px}table{border-collapse:collapse}td,th{border:1px solid #aaa;padding:7px}</style></head>
<body><h1>LH Digital Student Portal — Training Lab</h1>
<nav><a href="/">Home</a><a href="/profile">My profile</a><a href="/results">My results</a>
<a href="/search">Student search</a><a href="/logout">Logout</a></nav>
{% if user %}<p>Signed in as <b>{{user}}</b></p>{% endif %}{{body|safe}}</body></html>"""

def page(body):
    return render_template_string(SHELL, body=body, user=session.get("username"))
def uid():
    return session.get("user_id")

def owned_student(db, requested_id=None):
    """Return a student row only if it belongs to the signed-in user."""
    if requested_id is None:
        return db.execute("SELECT * FROM students WHERE owner_user_id=?", (uid(),)).fetchone()
    return db.execute("SELECT * FROM students WHERE id=? AND owner_user_id=?",
                      (requested_id, uid())).fetchone()

@app.route("/")
def home():
    if not uid():
        return page("""<h2>Sign in</h2><form method='post' action='/login'>
        <label>Username <input name='username'></label><br>
        <label>Password <input name='password' type='password'></label><button>Login</button></form>""")
    return page("<h2>Welcome</h2><p>Use the navigation to inspect fictional records.</p>")

@app.route("/login", methods=["POST"])
def login():
    username=request.form.get("username","")
    password=request.form.get("password","")
    # FIXED: parameterized query.
    db=connect()
    row=db.execute("SELECT id, username, role FROM users WHERE username = ? AND password = ?",
                   (username, password)).fetchone()
    db.close()
    if not row:
        return page("<p>Login failed.</p>"),401
    session["user_id"]=row["id"]; session["username"]=row["username"]; session["role"]=row["role"]
    return redirect(url_for("home"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/profile")
def profile():
    if not uid(): return redirect(url_for("home"))
    # FIXED: server decides ownership; the URL id is only a request
    requested=request.args.get("student_id",type=int)
    db=connect(); row=owned_student(db,requested); db.close()
    if not row: abort(404)
    return page(f"<h2>Student profile</h2><p>ID: {row['id']}</p><p>Name: {row['full_name']}</p>"
      f"<p>Matriculation: {row['matric_no']}</p><p>Department: {row['department']}</p>"
      f"<p>Level: {row['level']}</p><p>Email: {row['email']}</p>")

@app.route("/results")
def results():
    if not uid(): return redirect(url_for("home"))
    # FIXED: grades are fetched only for the record the server approved
    requested=request.args.get("student_id",type=int)
    db=connect(); student=owned_student(db,requested)
    if not student: db.close(); abort(404)
    rows=db.execute("SELECT course_code,course_title,score,grade FROM results WHERE student_id=?",
      (student["id"],)).fetchall(); db.close()
    body="<h2>Academic results</h2><table><tr><th>Code</th><th>Course</th><th>Score</th><th>Grade</th></tr>"
    body+="".join(f"<tr><td>{r['course_code']}</td><td>{r['course_title']}</td><td>{r['score']}</td><td>{r['grade']}</td></tr>" for r in rows)
    return page(body+"</table>")

@app.route("/search")
def search():
    if not uid(): return redirect(url_for("home"))
    term=request.args.get("q","")
    db=connect()
    # FIXED: the SQL text is fixed; the search term is passed separately as data.
    rows=db.execute("SELECT id,matric_no,full_name,department FROM students WHERE full_name LIKE ?",
                    (f"%{term}%",)).fetchall()
    db.close()
    body="""<h2>Student search</h2><form><input name='q'><button>Search</button></form>
    <table><tr><th>ID</th><th>Matric</th><th>Name</th><th>Department</th></tr>"""
    body+="".join(f"<tr><td>{r['id']}</td><td>{r['matric_no']}</td><td>{r['full_name']}</td><td>{r['department']}</td></tr>" for r in rows)
    return page(body+"</table>")

@app.route("/api/student/<int:student_id>")
def api_student(student_id):
    if not uid(): return {"error":"authentication required"},401
    # FIXED: same ownership helper as the other routes
    db=connect(); row=owned_student(db,student_id); db.close()
    if not row: return {"error":"not found"},404
    return {k:row[k] for k in ("id","matric_no","full_name","department","email")}
if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--init-db",action="store_true"); args=parser.parse_args()
    if args.init_db: init_db()
    else: app.run(host="127.0.0.1",port=5002,debug=False)
