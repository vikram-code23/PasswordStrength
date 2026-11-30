
from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

# Basic list of commonly used passwords
COMMON_PASSWORDS = {
    "password", "password123", "12345678",
    "qwerty123", "admin123", "iloveyou",
    "welcome123", "abc123", "letmein"
}


def analyze_password(password):

    feedback = []
    score = 0

    length = len(password)
    words = password.split()

    # Check common passwords
    if password.lower() in COMMON_PASSWORDS:
        return {
            "strength": "Weak",
            "score": 0,
            "type": "Common password",
            "feedback": ["This is a commonly used password. Choose a unique one."],
            "secure": False
        }

    # Check password length
    if length >= 16:
        score += 25
    else:
        feedback.append("Use at least 16 characters.")

    # Check character combinations
    has_upper = bool(re.search(r"[A-Z]", password))
    has_lower = bool(re.search(r"[a-z]", password))
    has_number = bool(re.search(r"[0-9]", password))
    has_symbol = bool(re.search(r"[^A-Za-z0-9\s]", password))

    # Detect random password format
    is_random = (
        length >= 16
        and has_upper
        and has_lower
        and has_number
        and has_symbol
    )

    # Detect passphrase format
    unique_words = len(set(w.lower() for w in words))
    is_passphrase = (
        4 <= len(words) <= 7
        and length >= 20
        and unique_words == len(words)
        and all(re.fullmatch(r"[A-Za-z]+", w) for w in words)
    )

    if has_upper:
        score += 10
    else:
        feedback.append("Include uppercase letters.")

    if has_lower:
        score += 10
    else:
        feedback.append("Include lowercase letters.")

    if has_number:
        score += 10
    else:
        feedback.append("Include numbers.")

    if has_symbol:
        score += 10
    else:
        feedback.append("Include special characters.")

    # Detect repeated characters
    if re.search(r"(.)\1{2,}", password):
        score -= 15
        feedback.append("Avoid repeating the same character.")

    # Detect simple sequences
    sequences = [
        "123456", "abcdef", "qwerty",
        "654321", "987654", "password"
    ]

    if any(seq in password.lower() for seq in sequences):
        score -= 20
        feedback.append("Avoid predictable sequences or keyboard patterns.")

    # Check for a single character repeated many times
    if len(set(password)) <= 2 and length >= 8:
        score -= 25
        feedback.append("Your password uses too few different characters.")

    # Passphrase scoring
    if is_passphrase:
        score = max(score, 75)
        feedback.append(
            "Passphrase format detected: 4–7 distinct words."
        )

    elif len(words) >= 4 and length >= 16:
        feedback.append(
            "Multiple words detected, but use 4–7 distinct words "
            "for a stronger passphrase."
        )

    # Identify password type
    if is_random:
        password_type = "Random password"
    elif is_passphrase:
        password_type = "Passphrase"
    else:
        password_type = "Standard password"

    score = max(0, min(100, score))

    # Determine strength
    if is_random or is_passphrase:
        strong_format = True
    else:
        strong_format = False

    if score >= 75 and strong_format and score >= 75:
        strength = "Strong"
    elif score >= 40:
        strength = "Medium"
    else:
        strength = "Weak"

    if not feedback:
        feedback.append("Good password structure!")

    feedback.append(
        "Use a different password for every account. "
        "Uniqueness cannot be verified from one password."
    )

    return {
        "strength": strength,
        "score": score,
        "type": password_type,
        "feedback": feedback,
        "secure": strength == "Strong"
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    data = request.get_json(silent=True) or {}
    password = data.get("password", "")

    if not isinstance(password, str):
        return jsonify({"error": "Invalid input."}), 400

    if not password or len(password) > 1024:
        return jsonify({
            "error": "Enter a password between 1 and 1024 characters."
        }), 400

    result = analyze_password(password)

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=False)