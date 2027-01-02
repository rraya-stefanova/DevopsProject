from src.database.clickhouse_connection import ClickhouseClient
from src.misc.misc import get_logger

logger = get_logger()


def main():
    db = None
    try:
        logger.info("Starting database setup")
        db = ClickhouseClient()
        db.setup()
        logger.info("Database setup completed")
    except Exception:
        logger.exception("Database setup failed")
        raise
    finally:
        if db is not None:
            db.close()


if __name__ == "__main__":
    main()
