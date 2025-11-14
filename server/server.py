from flask import Flask, jsonify, request
from flask_cors import CORS
from db_loader import load_data
import traceback
import math

app = Flask(__name__)
CORS(app)  # Allow React frontend to connect

# --- 🧩 Add this helper function ---
def sanitize_json(obj):
    """Recursively replace NaN/Infinity with None to make data JSON-safe."""
    if isinstance(obj, list):
        return [sanitize_json(v) for v in obj]
    elif isinstance(obj, dict):
        return {k: sanitize_json(v) for k, v in obj.items()}
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    else:
        return obj

# --- 📊 Department endpoint ---
@app.route("/api/department", methods=["GET"])
def get_department_data():
    try:
        df = load_data()
        department = request.args.get("department")
        semester = request.args.get("semester")

        filtered = df.copy()

        if department:
            filtered = filtered[filtered["Department"].str.lower() == department.lower()]
        if semester:
            filtered = filtered[filtered["Semester"].astype(str) == str(semester)]

        total_students = len(filtered)
        avg_marks = filtered["Grand_Total_Marks"].mean() if total_students > 0 else 0

        result = {
            "total_students": total_students,
            "avg_marks": round(avg_marks, 2),
            "data": filtered.head(10).to_dict(orient="records")
        }

        # ✅ Sanitize before returning
        safe_result = sanitize_json(result)
        return jsonify(safe_result)

    except Exception as e:
        print("❌ ERROR:", e)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# --- 🧠 Overview endpoint ---
@app.route("/api/overview", methods=["GET"])
def get_overview():
    try:
        df = load_data()
        if isinstance(df, dict) and "error" in df:
            return jsonify(df), 500

        total_students = len(df)

        students_per_department = (
            df.groupby("Department")
            .size()
            .reset_index(name="Total_Students")
            .to_dict(orient="records")
        )

        avg_marks_per_department = (
            df.groupby("Department")["Grand_Total_Marks"]
            .mean()
            .reset_index(name="Average_Marks")
            .to_dict(orient="records")
        )

        result = {
            "total_students": total_students,
            "students_per_department": students_per_department,
            "avg_marks_per_department": avg_marks_per_department
        }

        # ✅ Sanitize before jsonify
        safe_result = sanitize_json(result)
        return jsonify(safe_result)

    except Exception as e:
        print("❌ ERROR (overview):", e)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
