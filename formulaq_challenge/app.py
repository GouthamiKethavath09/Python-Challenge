from flask import Flask, redirect, url_for, session, render_template, request
from authlib.integrations.flask_client import OAuth
from datetime import datetime
import pytz
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
# app.secret_key = os.getenv("SECRET_KEY")
app.secret_key = "a_very_secret_random_string_123"

# OAuth setup
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    access_token_url='https://oauth2.googleapis.com/token',
    access_token_params=None,
    authorize_url='https://accounts.google.com/o/oauth2/auth',
    authorize_params={
        "access_type": "offline",
        "prompt": "consent"
    },
    api_base_url='https://www.googleapis.com/oauth2/v2/',
    client_kwargs={'scope': 'openid email profile'},
)

def get_india_time():
    ist = pytz.timezone("Asia/Kolkata")
    now = datetime.now(ist)
    # format nicely
    return now.strftime("%d-%m-%Y %I:%M:%S %p")

@app.route("/")
def index():
    user = session.get("user")
    india_time = None
    design_output = None

    if user:
        india_time = get_india_time()
        design_output = session.get("design_output")

    return render_template("home.html",user=user,india_time=india_time,design_output=design_output)

@app.route("/login")
def login():
    redirect_uri = url_for("auth_callback", _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route("/auth/callback")
def auth_callback():
    token = google.authorize_access_token()
    resp = google.get('userinfo')
    user_info = resp.json()

    session["user"] = {
        "name": user_info.get("name"),
        "email": user_info.get("email"),
        "picture": user_info.get("picture"),
    }
    return redirect(url_for("index"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

WORD = "FORMULAQSOLUTIONS"

def generate_design(n_lines: int) -> str:
    res = []
    length = len(WORD)

    # upper part
    for i in range(n_lines // 2):
        left = WORD[:i+1]
        right = WORD[-(i+1):]
        middle_len = max(0, i * 2 - 1)
        if middle_len == 0:
            line = left[0]
        else:
            line = f"{left[-1]}{'-' * middle_len}{right[0]}"
        res.append(line)

    # middle line
    res.append(WORD[:min(length, n_lines)])

    # lower part (mirror of upper)
    for i in range(n_lines // 2 - 1, -1, -1):
        left = WORD[:i+1]
        right = WORD[-(i+1):]
        middle_len = max(0, i * 2 - 1)
        if middle_len == 0:
            line = left[0]
        else:
            line = f"{left[-1]}{'-' * middle_len}{right[0]}"
        res.append(line)

    return "\n".join(res)

@app.route("/design", methods=["POST"])
def design():
    user = session.get("user")
    if not user:
        return redirect(url_for("index"))  # must be logged in

    try:
        n = int(request.form.get("lines", 0))
    except ValueError:
        n = 0

    if n < 1:
        n = 1
    if n > 100:
        n = 100

    design_output = generate_design(n)
    session["design_output"] = design_output
    return redirect(url_for("index"))
if __name__ == "__main__":
    app.run(debug=True)