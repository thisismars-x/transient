# coding: utf8
# utilities
import json
from typing import Final, Mapping
from types import MappingProxyType
domain:Final[str]="@pcampus.edu.np"
path:Final[str]="./data.json"
def load_client_auth(path:str|bytes)->dict: return json.load(open(path, "r"))
def verify_client_auth(m:Mapping)->bool: return bool(m.get("id", False) and m.get("secret", False))
auth_data=MappingProxyType(load_client_auth(path)) # view-only of dict
if(not verify_client_auth(auth_data)): raise RuntimeError("Missing one, or both fields, namely 'id' and 'secret'")
# main
from flask import Flask, session, url_for, redirect
from authlib.integrations.flask_client import OAuth
app:Final[Flask]=Flask(__name__)
app.secret_key=auth_data.get("secret_flask", auth_data["secret"])
oauth:Final[OAuth]=OAuth(app)
config:Final[dict]=dict(name="google", client_id=auth_data["id"], client_secret=auth_data["secret"],
                       server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
                       client_kwargs=dict(scope="openid email profile"))
oauth.register(**config)
@app.route("/")
def index()->str:
    return f"""
    Logged in as {session['user']['email']} <br>
    <a href="/logout">Logout</a>
    """ if 'user' in session else f"""<a href="/login">Login with Google</a>"""
@app.route("/login")
def login(): return oauth.google.authorize_redirect(url_for("auth", _external=True))
@app.route("/auth")
def auth()->tuple[str, int]:
    token=oauth.google.authorize_access_token()
    user=token["userinfo"]
    email=user.get("email")
    verified = user.get("email_verified", False)
    if verified and email.endswith(domain):
        session["user"] = user
        return redirect("/")
    return "Access denied: not a university email", 403
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

if __name__ == "__main__": app.run(debug=True)
