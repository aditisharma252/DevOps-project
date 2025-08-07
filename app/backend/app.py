from flask import Flask, request, jsonify, g, send_from_directory
from flask_cors import CORS
import sqlite3
import os
from datetime import date

# Database path
DATABASE = os.path.join(os.path.abspath(os.path.dirname(__file__)), "survey.db")

app = Flask(__name__)
CORS(app)


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


def init_db():
    with app.app_context():
        db = get_db()
        db.execute("""
            CREATE TABLE IF NOT EXISTS responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER,
                plant TEXT NOT NULL,
                address TEXT,
                planted_date TEXT NOT NULL
            );
        """)
        db.commit()


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


@app.route("/responses", methods=["GET"])
def list_responses():
    db = get_db()
    cur = db.execute("SELECT * FROM responses ORDER BY id DESC")
    rows = [dict(r) for r in cur.fetchall()]
    return jsonify(rows), 200


@app.route("/responses", methods=["POST"])
def add_response():
    data = request.get_json()
    name = data.get("name", "").strip()
    age = data.get("age")
    plant = data.get("plant", "").strip()
    address = data.get("address", "").strip()
    planted_date = data.get("planted_date", "").strip()

    if not name or not plant:
        return jsonify({"error": "Name and plant are required"}), 400

    try:
        age_int = int(age) if age not in (None, "", []) else None
    except ValueError:
        return jsonify({"error": "Age must be a number"}), 400

    if not planted_date:
        # default to World Environment Day of current year: June 5
        year = date.today().year
        planted_date = f"{year}-06-05"

    db = get_db()
    db.execute(
        "INSERT INTO responses (name, age, plant, address, planted_date) VALUES (?, ?, ?, ?, ?)",
        (name, age_int, plant, address, planted_date),
    )
    db.commit()
    return jsonify({"message": "Response recorded"}), 201


@app.route("/responses/<int:resp_id>", methods=["DELETE"])
def delete_response(resp_id):
    db = get_db()
    db.execute("DELETE FROM responses WHERE id = ?", (resp_id,))
    db.commit()
    return jsonify({"message": "Deleted"}), 200


@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static'),
                               'favicon.ico', mimetype='image/vnd.microsoft.icon')


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
