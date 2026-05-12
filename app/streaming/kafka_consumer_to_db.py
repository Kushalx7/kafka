from pymongo import MongoClient
from sqlalchemy import create_engine
from elasticsearch import Elasticsearch

from app.utils.kafka_helpers import create_consumer
from app.utils.config import (
    MONGO_URI, MONGO_DB, MONGO_COLLECTION,
    POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB,
    POSTGRES_USER, POSTGRES_PASSWORD,
    ELASTICSEARCH_HOST
)

consumer = create_consumer()

mongo_client = MongoClient(MONGO_URI)
mongo_col = mongo_client[MONGO_DB][MONGO_COLLECTION]

pg_engine = create_engine(
    f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)

es = Elasticsearch(ELASTICSEARCH_HOST)

def store_postgres(record):
    query = """
    INSERT INTO live_stock_prices (symbol, timestamp, price, volume, open, high, low, close)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    with pg_engine.raw_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            query,
            (
                record["symbol"], record["timestamp"], record["price"],
                record["volume"], record["open"], record["high"],
                record["low"], record["close"]
            )
        )
        conn.commit()

def store_elasticsearch(record):
    es.index(index="stock-prices", document=record)

def run_consumer():
    for message in consumer:
        record = message.value
        try:
            mongo_col.insert_one(record)
            store_postgres(record)
            store_elasticsearch(record)
            print(f"Stored: {record}")
        except Exception as e:
            print(f"Storage error: {e}")

if __name__ == "__main__":
    run_consumer()
