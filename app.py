from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Allows frontend (HTML/JS) to communicate with backend

# ---------- Helper: Simple Scoring Logic ----------
def score_tasks(answers):
    """
    Takes user answers dictionary and returns per-task scores (0–10) and overall risk.
    """
    scores = {}

    # 1. Picture Description Task
    desc = answers.get("Picture Description Task", "").lower()
    if len(desc.split()) > 20:
        scores["Picture Description Task"] = 10
    elif len(desc.split()) > 10:
        scores["Picture Description Task"] = 7
    elif len(desc.split()) > 5:
        scores["Picture Description Task"] = 4
    else:
        scores["Picture Description Task"] = 2

    # 2. Story Reading and Word Repetition Detection
    story = answers.get("Story Reading and Word Repetition Detection", "").lower()
    scores["Story Reading and Word Repetition Detection"] = 10 if "umbrella" in story else 5

    # 3. Word Fluency Test
    fluency = answers.get("Word Fluency Test", "").lower()
    scores["Word Fluency Test"] = 10 if fluency else 5  # Voice task placeholder

    # 4. Visual Memory
    pattern = answers.get("Visual Memory", "").upper()
    scores["Visual Memory"] = 10 if pattern == "B" else 5

    # 5. Problem-Solving and Conditional Logic
    logic = answers.get("Problem-Solving and Conditional Logic", "")
    if "5" in logic or "10 pencils" in logic:
        scores["Problem-Solving and Conditional Logic"] = 10
    else:
        scores["Problem-Solving and Conditional Logic"] = 5

    # 6. Object-Location Recall
    recall = answers.get("Object-Location Recall", "").lower()
    if len(recall.split()) > 15:
        scores["Object-Location Recall"] = 10
    elif len(recall.split()) > 8:
        scores["Object-Location Recall"] = 7
    else:
        scores["Object-Location Recall"] = 4

    # 7. Sentence Repetition Task
    repeat = answers.get("Sentence Repetition Task", "").lower()
    scores["Sentence Repetition Task"] = 10 if "quick brown fox" in repeat else 5

    # 8. Critical Thinking Scenario
    think = answers.get("Critical Thinking Scenario", "").lower()
    if any(word in think for word in ["run", "call", "safe", "help"]):
        scores["Critical Thinking Scenario"] = 10
    else:
        scores["Critical Thinking Scenario"] = 5

    # 9. Delayed Recall Task
    recall2 = answers.get("Delayed Recall Task", "").lower()
    scores["Delayed Recall Task"] = 10 if "umbrella" in recall2 else 5

    # 10. Pattern Continuation and Logical Reasoning Task
    seq = answers.get("Pattern Continuation and Logical Reasoning Task", "").replace(",", " ")
    seq_values = [v.strip() for v in seq.split() if v.strip()]
    scores["Pattern Continuation and Logical Reasoning Task"] = 10 if seq_values else 5

    return scores


# ---------- Endpoint ----------
@app.route('/calculate_risk', methods=['POST'])
def calculate_risk():
    try:
        user_data = request.get_json()
        if not user_data:
            return jsonify({"error": "No data received"}), 400

        # Get individual task scores
        task_scores = score_tasks(user_data)

        # Calculate overall
        total_score = sum(task_scores.values())
        max_score = len(task_scores) * 10
        risk_percent = (total_score / max_score) * 100

        # Determine risk level
        if risk_percent >= 80:
            risk_level = "Low"
        elif risk_percent >= 50:
            risk_level = "Moderate"
        else:
            risk_level = "High"

        return jsonify({
            "risk_level": risk_level,
            "risk_percent": risk_percent,
            "task_scores": task_scores
        })

    except Exception as e:
        print("Error:", e)
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
