import os
from dotenv import load_dotenv
from flask import Flask, render_template

load_dotenv()

app = Flask(__name__, static_folder="public", static_url_path="")

APPS_SCRIPT_URL = (
    os.environ.get("APPS_SCRIPT_URL")
    or "https://script.google.com/macros/s/AKfycbzE8_W2ZanKBigO2dGz0eNX0uaj_Kx7LW3GAmVQ64ZgSSW3GvkAEK0AFKHIukIOD2Sb/exec"
).strip()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/daftar")
def daftar():
    return render_template("daftarlomba.html", script_url=APPS_SCRIPT_URL)


@app.route("/berhasil")
def berhasil():
    return render_template("berhasil.html")


if __name__ == "__main__":
    app.run(debug=True)
