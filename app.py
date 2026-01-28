from flask import Flask, render_template, request, jsonify
from datetime import datetime, timedelta
import json
import os

app = Flask(__name__)

DATA_FILE = "attendance_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {"students": [], "records": []}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/students", methods=["GET"])
def get_students():
    data = load_data()
    return jsonify(data["students"])

@app.route("/api/students", methods=["POST"])
def add_student():
    data = load_data()
    student_name = request.json.get("name")
    if student_name:
        student = {
            "id": len(data["students"]) + 1,
            "name": student_name,
            "added_date": datetime.now().strftime("%Y-%m-%d")
        }
        data["students"].append(student)
        save_data(data)
        return jsonify(student), 201
    return jsonify({"error": "Name required"}), 400

@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    data = load_data()
    data["students"] = [s for s in data["students"] if s["id"] != student_id]
    save_data(data)
    return jsonify({"success": True})

@app.route("/api/attendance", methods=["POST"])
def mark_attendance():
    data = load_data()
    student_id = request.json.get("student_id")
    status = request.json.get("status")  # "present" or "absent"
    date = request.json.get("date", datetime.now().strftime("%Y-%m-%d"))
    
    record = {
        "student_id": student_id,
        "date": date,
        "status": status,
        "timestamp": datetime.now().isoformat()
    }
    data["records"].append(record)
    save_data(data)
    return jsonify(record), 201

@app.route("/api/attendance", methods=["GET"])
def get_attendance():
    data = load_data()
    student_id = request.args.get("student_id")
    if student_id:
        records = [r for r in data["records"] if r["student_id"] == int(student_id)]
    else:
        records = data["records"]
    return jsonify(records)

@app.route("/api/report", methods=["GET"])
def get_report():
    data = load_data()
    student_id = request.args.get("student_id")
    
    student_records = [r for r in data["records"] if r["student_id"] == int(student_id)]
    total = len(student_records)
    present = len([r for r in student_records if r["status"] == "present"])
    absent = total - present
    percentage = (present / total * 100) if total > 0 else 0
    
    return jsonify({
        "total": total,
        "present": present,
        "absent": absent,
        "percentage": round(percentage, 2)
    })

if __name__ == "__main__":
    app.run(debug=True)