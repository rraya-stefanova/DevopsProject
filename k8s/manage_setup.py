from src.database.clickhouse_connection import ClickhouseClient
from logging import getLogger

logger = getLogger(__name__)

def main():
    db = ClickhouseClient()
    try:
        logger.info("Starting database setup")
        db.setup()
        logger.info("Database setup completed")
    except Exception as err:
        logger.error("Unsuccessful setup", err)
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
