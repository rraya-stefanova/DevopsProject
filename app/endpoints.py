from flask import Flask

from database.clickhouse_connection import ClickhouseClient

app = Flask(__name__)
client = ClickhouseClient()

@app.route('/api/health')
def health():
    return "Healthy"

@app.route('/api/ready')
def ready():
    return "Ready"

@app.route('/api/get_users')
def get_users():
    users = client.get_users()
