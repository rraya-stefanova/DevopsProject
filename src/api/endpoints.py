from fastapi import FastAPI

from database.clickhouse_connection import ClickhouseClient
from fastapi.responses import JSONResponse

def create_app():
    app = FastAPI()
    client = ClickhouseClient()

    @app.get('/api/health')
    def health():
        return JSONResponse({'status': 'healthy'}, status_code=200)

    @app.get('/api/ready')
    def ready():
        try:
            client.test_ready()
        except Exception as e:
            return JSONResponse(status_code=503, content={'message': str(e)})
        return JSONResponse({'status': 'ready'}, status_code=200)

    @app.get('/api/get_users')
    def get_users():
        users = client.get_users()
        return users

    return app