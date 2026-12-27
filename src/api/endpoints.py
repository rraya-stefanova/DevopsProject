import datetime

from contextlib import asynccontextmanager

from clickhouse_connect.driver.exceptions import ClickHouseError
from fastapi import FastAPI, Request, HTTPException, Depends
from pydantic import BaseModel, Field
from src.database.clickhouse_connection import ClickhouseClient
from fastapi.responses import JSONResponse
from src.misc.misc import get_logger

logger = get_logger()

class User(BaseModel):
    username: str = Field(min_length=1,max_length=50)
    credit: float

class Event(BaseModel):
    winner_id: str = Field(min_length=1,max_length=50)
    type: str = Field(min_length=1, max_length=128)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.client = ClickhouseClient()

    try:
        yield
    finally:
        app.state.client.close()

def get_client(request: Request):
    return request.app.state.client

def create_app():
    app = FastAPI(title='Tournament API', lifespan=lifespan)

    @app.get('/api/health')
    def health():
        return {'status': 'healthy'}

    @app.get('/api/ready')
    def ready(client=Depends(get_client)):
        try:
            client.test_ready()
        except Exception as e:
            return JSONResponse(status_code=503, content={'message': str(e)})
        return JSONResponse({'status': 'ready'}, status_code=200)

    @app.get('/api/get_users')
    def get_users(client=Depends(get_client)):
        try:
            users = client.get_users()
        except Exception as e:
            logger.exception("Unable to get users")
            raise HTTPException(status_code=503, detail=str(e))
        return users

    @app.get('/api/daily_activity')
    def daily_activity(days: int, client=Depends(get_client)):
        try:
            response = client.daily(days)
        except Exception as e:
            logger.exception("Unable to get daily activity")
            raise HTTPException(status_code=503, detail=str(e))
        return response

    @app.get("/api/leaderboard")
    def leaderboard(limit: int, client=Depends(get_client)):
        try:
            response = client.leaderboard(limit)
        except Exception as e:
            logger.exception("Unable to get leaderboard")
            raise HTTPException(status_code=503, detail=str(e))
        return response

    @app.post("/api/users", status_code=201)
    def insert_user(user: User, client=Depends(get_client)):
        try:
            result = client.insert_user(user.username, user.credit)

        except (ClickHouseError, OSError) as e:
            logger.exception("Unable to insert user")
            raise HTTPException(status_code=503,
                                detail="Unable to insert user") from e
        return result

    @app.get("/api/events")
    def get_events(
        limit: int = Query(50, ge=1, le=500),
        winner_id: str | None = Query(None, min_length=1, max_length=50),
        event_type: str | None = Query(None, alias="type", min_length=1, max_length=128),
        client=Depends(get_client)
    ):
        try:
            result = client.get_events(limit,winner_id,event_type)

        except (ClickHouseError, OSError) as e:
            logger.exception("Unable to retrieve events")
            raise HTTPException(status_code=503,detail="Unable to retrieve events") from e
        return result

    @app.post("/api/events", status_code=201)
    def insert_event(event: Event, client=Depends(get_client)):
        try:
            created, missing = client.insert_events([(event.winner_id, event.type)])
        except (ClickHouseError, OSError) as e:
            logger.exception("Unable to insert event")
            raise HTTPException(status_code=503,
                                detail="Unable to insert event") from e
        if missing:
            raise HTTPException(status_code=404,detail="Winner not found")

        return created[0]

    @app.post("/api/events/batch", status_code=201)
    def insert_batch(events: list[Event] = Body(min_length=1,max_length=1000),
                     client=Depends(get_client)):
        try:
            rows = [(event.winner_id, event.type) for event in events]
            created, missing = client.insert_events(rows)
        except (ClickHouseError, OSError) as e:
            logger.exception("Unable to insert events")
            raise HTTPException(status_code=503,
                                detail="Unable to insert events") from e

        if missing:
            raise HTTPException(status_code=404,
                                detail={"unknown_winner_ids": missing})

        return {
            "inserted": len(created),
            "events": created
        }

    @app.get("/api/stats")
    def stats(client=Depends(get_client)):
        try:
            result = client.stats()

        except (ClickHouseError, OSError) as e:
            logger.exception("Unable to retrieve statistics")
            raise HTTPException(status_code=503,
                                detail="Unable to retrieve statistics") from e

        return result

    @app.get("/api/daily_activity")
    def daily_activity(days: int = Query(7, ge=1, le=365),
                       client=Depends(get_client)):
        try:
            response = client.daily(days)

        except (ClickHouseError, OSError) as e:
            logger.exception("Unable to retrieve daily activity")

            raise HTTPException(status_code=503,
                                detail="Unable to retrieve daily activity") from e

        return response

    @app.get("/api/aggregated_activity")
    def aggregated_activity(
            days: int = Query(7, ge=1, le=365),
            client=Depends(get_client)
    ):
        try:
            response = client.statistics(days)

        except (ClickHouseError, OSError) as e:
            logger.exception("Unable to retrieve aggregated activity")

            raise HTTPException(status_code=503,
                                detail="Unable to retrieve aggregated activity") from e

        return response

    @app.get("/api/leaderboard")
    def leaderboard(limit: int = Query(10, ge=1, le=100),
                    client=Depends(get_client)):
        try:
            response = client.leaderboard(limit)

        except (ClickHouseError, OSError) as e:
            logger.exception("Unable to retrieve leaderboard")

            raise HTTPException(status_code=503,
                                detail="Unable to retrieve leaderboard") from e

        return response

    return app