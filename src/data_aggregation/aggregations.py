from src.database.clickhouse_connection import ClickhouseClient
from src.misc.misc import get_logger

logger = get_logger(__name__)

def main():
    db = None
    try:
        logger.info("Starting daily aggregation")
        db = ClickhouseClient()
        db.aggregate()
        logger.info("Daily statistics updated")
    except Exception:
        logger.exception("Daily aggregation failed")
        raise
    finally:
        if db is not None:
            db.close()

if __name__ == "__main__":
    main()