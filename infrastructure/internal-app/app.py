import os
import psycopg2
from flask import Flask, jsonify, request
from psycopg2.extras import RealDictCursor
from api_auth import authorized

app = Flask(__name__)


def get_db_connection():
    return psycopg2.connect(host=os.environ['APP_DB_HOST'],port=os.environ['APP_DB_PORT'],
        dbname=os.environ['APP_DB_NAME'],user=os.environ['APP_DB_USER'],
        password=os.environ['APP_DB_PASSWORD'],connect_timeout=5)


@app.route('/')
def index():
    return jsonify(service='Aegis Industries internal directory',status='online')


@app.route('/health')
def health():
    return jsonify(status='healthy'),200


@app.route('/ready')
def ready():
    conn=None
    try:
        conn=get_db_connection()
        with conn.cursor() as cursor:
            # Exercises table existence AND the application's SELECT permission; discard data.
            cursor.execute('SELECT id FROM corporate.employees LIMIT 1')
            cursor.fetchone()
        return jsonify(status='ready'),200
    except psycopg2.Error:
        app.logger.error('Readiness database check failed')
        return jsonify(status='unavailable'),503
    finally:
        if conn is not None: conn.close()


@app.route('/employees')
def employees():
    try:
        valid=authorized(request.headers.get('Authorization',''),
            os.environ.get('APP_API_TOKEN_FILE','/run/secrets/api-token'))
    except (OSError,ValueError):
        app.logger.error('Service API authentication is not configured')
        return jsonify(error='Service unavailable'),503
    if not valid:
        return jsonify(error='Authentication required'),401,{'WWW-Authenticate':'Bearer'}
    conn=None
    try:
        conn=get_db_connection()
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute('SELECT id, full_name, department, email FROM corporate.employees ORDER BY id')
            return jsonify(cursor.fetchall())
    except psycopg2.Error:
        app.logger.error('Employee directory database operation failed')
        return jsonify(error='Database unavailable'),503
    finally:
        if conn is not None: conn.close()
