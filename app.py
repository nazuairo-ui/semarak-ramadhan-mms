import os
from flask import Flask, render_template

app = Flask(__name__, static_folder="public", static_url_path="")

APPS_SCRIPT_URL = os.environ.get(
    "APPS_SCRIPT_URL",
    "https://script.google.com/macros/s/AKfycbySewKBZ092GIRaHTzikVFzHxVlhjcrf-YinFJWDT3ZvCmmlTjWO4V6YB13sC7Xyfoq/exec",
)

# id deploynya AKfycbySewKBZ092GIRaHTzikVFzHxVlhjcrf-YinFJWDT3ZvCmmlTjWO4V6YB13sC7Xyfoq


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
