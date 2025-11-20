from flask import Flask, redirect, url_for, session, request, render_template_string
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests
from dotenv import load_dotenv
import os
from datetime import datetime
import pytz
from phase2 import generate_pattern

load_dotenv()

app = Flask(__name__)
app.secret_key = "your-secret-key"

os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

# Load from .env
google_config = {
    "web": {
        "client_id": os.getenv("GOOGLE_CLIENT_ID", ""),
        "project_id": os.getenv("GOOGLE_PROJECT_ID", ""),
        "auth_uri": os.getenv("GOOGLE_AUTH_URI", ""),
        "token_uri": os.getenv("GOOGLE_TOKEN_URI", ""),
        "auth_provider_x509_cert_url": os.getenv("GOOGLE_AUTH_PROVIDER_CERT_URL", ""),
        "client_secret": os.getenv("GOOGLE_CLIENT_SECRET", ""),
        "redirect_uris": [os.getenv("GOOGLE_REDIRECT_URI", "")],
        "javascript_origins": [os.getenv("GOOGLE_JS_ORIGIN", "")]
    }
}


flow = Flow.from_client_config(
    google_config,
    scopes=[
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile",
        "openid"
    ]
)
flow.redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")

home_page = """
<h2>Phase 1: Authentication</h2>
<a href="/login"><button>Sign in with Google</button></a>
"""

authenticated_page = """
<div style="border:1px solid #ccc; padding:20px; width:600px; border-radius:10px;">
    <h2>Hello {{name}} <a href="/logout" style="font-size:18px;">[Sign out]</a></h2>
    <p>You are signed in with the email <b>{{email}}</b></p>
    <p>Current Indian Time: <b>{{time}}</b></p>
</div>

<hr>

<h3>Phase 2: Printing Design</h3>

<form method="post" action="/design">
    <label>Number of Lines (Max 100):</label>
    <input type="number" name="lines" max="100" required>
    <button type="submit">Display</button>
</form>

<pre>{{output}}</pre>
"""

@app.route("/")
def index():
    return render_template_string(home_page)

@app.route("/login")
def login():
    authorization_url, state = flow.authorization_url()
    session["state"] = state
    return redirect(authorization_url)

@app.route("/callback")
def callback():
    flow.fetch_token(authorization_response=request.url)

    if session["state"] != request.args["state"]:
        return "Invalid state parameter", 400

    credentials = flow.credentials
    request_session = requests.Request()

    user_info = id_token.verify_oauth2_token(
        credentials._id_token,
        request_session,
        os.getenv("GOOGLE_CLIENT_ID")
    )

    session["email"] = user_info.get("email")
    session["name"] = user_info.get("name")

    ist = pytz.timezone("Asia/Kolkata")
    current_time = datetime.now(ist).strftime("%Y-%m-%d %H:%M:%S")

    return render_template_string(
        authenticated_page,
        email=session["email"],
        name=session["name"],
        time=current_time,
        output=""
    )

@app.route("/design", methods=["POST"])
def design():
    n = int(request.form["lines"])
    output = generate_pattern(n)

    ist = pytz.timezone("Asia/Kolkata")
    current_time = datetime.now(ist).strftime("%Y-%m-%d %H:%M:%S")

    return render_template_string(
        authenticated_page,
        email=session["email"],
        name=session["name"],
        time=current_time,
        output=output
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
