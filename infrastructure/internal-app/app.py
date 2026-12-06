import os
import psycopg2

from flask import Flask, jsonify
from psycopg2.extras import RealDictCursor

app = Flask(__name__)


def get_db_connection():
    return psycopg2.connect(
        host=os.environ["APP_DB_HOST"],
        port=os.environ["APP_DB_PORT"],
        dbname=os.environ["APP_DB_NAME"],
        user=os.environ["APP_DB_USER"],
        password=os.environ["APP_DB_PASSWORD"],
        connect_timeout=5
    )


@app.route("/")
def index():
    return jsonify({
        "service": "AIS Internal Application",
        "status": "online"
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/employees")
def employees():
    conn = None

    try:
        conn = get_db_connection()

        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                "SELECT id, full_name, department, email "
                "FROM corporate.employees"
            )
            return jsonify(cursor.fetchall())

    except psycopg2.Error:
        app.logger.exception("Database connection or query failed")
        return jsonify({"error": "Database unavailable"}), 503

    finally:
        if conn is not None:
            conn.close()
