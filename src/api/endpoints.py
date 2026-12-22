from fastapi import FastAPI

from src.database.clickhouse_connection import ClickhouseClient
from fastapi.responses import JSONResponse

def create_app():
    app = FastAPI(title='Tournament API')
    client = ClickhouseClient()

    @app.get('/api/health')
    def health():
        return {'status': 'healthy'}

    @app.get('/api/ready')
    def ready():
        try:
            client.test_ready()
        except Exception as e:
            return JSONResponse(status_code=503, content={'message': str(e)})
        return JSONResponse({'status': 'ready'}, status_code=200)

    @app.get('/api/get_users')
    def get_users():
        return client.get_users()

    @app.get('/api/daily_activity')
    def daily_activity(days: int):
        return client.daily(days)

    return app