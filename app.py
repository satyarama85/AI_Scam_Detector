
from flask import Flask, render_template, request, redirect, url_for, Response
import json
import os
from datetime import datetime

app = Flask(__name__)

suspicious_words = [
    "win money", "free prize", "urgent",
    "send otp", "click here", "bank account",
    "job offer", "work from home",
    "registration fee", "pay money",
    "guaranteed salary", "verify your account",
    "password expired", "account blocked"
]

suspicious_links = [
    "bit.ly", "tinyurl.com", "t.co",
    "goo.gl", "is.gd", "cutt.ly",
    "shorturl.at", "free-gift",
    "claim-prize", "login-verify"
]

HISTORY_FILE = "scan_history.json"


def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as file:
            return json.load(file)
    return []


def save_history(history):
    with open(HISTORY_FILE, "w") as file:
        json.dump(history, file, indent=4)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/scan", methods=["POST"])
def scan():
    message = request.form.get("message", "").strip()

    message_lower = message.lower()
    matched_items = []

    for word in suspicious_words:
        if word in message_lower:
            matched_items.append(word)

    for link in suspicious_links:
        if link in message_lower:
            matched_items.append(link)

    score = len(matched_items)

    if score >= 2:
        risk = "HIGH RISK"
    elif score == 1:
        risk = "MEDIUM RISK"
    else:
        risk = "LOW RISK"

    total_indicators = len(suspicious_words) + len(suspicious_links)
    percentage = (score / total_indicators) * 100

    history = load_history()

    history.append({
        "message": message,
        "risk": risk,
        "score": score,
        "percentage": round(percentage, 2),
        "date": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    })

    save_history(history)

    return render_template(
        "index.html",
        message=message,
        risk=risk,
        score=score,
        percentage=round(percentage, 2),
        matched_items=matched_items
    )


@app.route("/history")
def history_page():
    history = load_history()
    return render_template("history.html", history=history)


@app.route("/clear-history", methods=["POST"])
def clear_history():
    save_history([])
    return redirect(url_for("history_page"))


@app.route("/download-report")
def download_report():
    history = load_history()

    report = "SECURESCAN - SCAN REPORT\n"
    report += "=" * 40 + "\n\n"

    for i, item in enumerate(history, 1):
        report += f"Scan {i}\n"
        report += f"Message: {item['message']}\n"
        report += f"Risk: {item['risk']}\n"
        report += f"Indicators: {item['score']}\n"
        report += f"Percentage: {item['percentage']}%\n"
        report += f"Date: {item['date']}\n"
        report += "-" * 40 + "\n"

    return Response(
        report,
        mimetype="text/plain",
        headers={
            "Content-Disposition": "attachment; filename=SecureScan_Report.txt"
        }
    )


if __name__ == "__main__":
    app.run(debug=True)
