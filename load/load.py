import logging

import numpy as np
import pandas as pd
from psycopg import sql

logger = logging.getLogger(__name__)

ALLOWED_TABLES = {"customer","rental","payment"}

async def create_sakila_analytics_table(conn):

    query = (
        "CREATE TABLE IF NOT EXISTS customer_summary ("
        "customer_id int primary key,"
        "first_name varchar(50) not null,"
        "last_name varchar(50) not null,"
        "email varchar(100) not null,"
        "rental_count int not null,"
        "total_paid_cents bigint,"
        "last_rental_date timestamp"
        ") "
    )

    async with conn.cursor() as cur:
        await cur.execute(query)

async def create_watermark_table(table_name:str,col_type:str,conn):

    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Unsupported table name: {table_name}")

    col_types = {
                "TIMESTAMP":sql.SQL("TIMESTAMP"),"TIMESTAMPTZ": sql.SQL("TIMESTAMPTZ"),
                 "VARCHAR":sql.SQL("VARCHAR"),"INTEGER":sql.SQL("INTEGER")
                 }

    if col_type.upper() not in col_types:
        raise ValueError(f"Unsupported column type: {col_type}")
    
    watermark_table_name = sql.Identifier(f"{table_name}_watermark")
    watermark_type = col_types[col_type.upper()]

    query = sql.SQL("""
            CREATE TABLE IF NOT EXISTS {table}(
            source_table VARCHAR(50) PRIMARY KEY,
            watermark {dtype} NOT NULL,
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """).format(table=watermark_table_name,dtype=watermark_type)

    async with conn.cursor() as cur:
        await cur.execute(query)
    


def convert_val(val):

    if val is None or pd.isna(val):
        return None
    elif isinstance(val, np.integer):
        return int(val)
    elif isinstance(val, pd.Timestamp):
        return val.to_pydatetime()
    else:
        return val


def to_list_of_tuples(df: pd.DataFrame):

    cols = df.columns

    return [
        tuple(convert_val(v) for v in row)
        for row in df[cols].itertuples(index=False, name=None)
    ]


async def upsert_summary(conn, df, rows_per_chunk=100):

    await create_sakila_analytics_table(conn=conn)
    df = df.replace({np.nan: None, pd.NA: None})

    if df.empty:
        return

    records = to_list_of_tuples(df)

    query = """INSERT INTO customer_summary(customer_id,first_name,last_name,email,rental_count,
                        last_rental_date,total_paid_cents)
            VALUES(%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT(customer_id) DO UPDATE 
            SET 
            first_name = EXCLUDED.first_name,
            last_name = EXCLUDED.last_name,
            email = EXCLUDED.email,
            rental_count = EXCLUDED.rental_count,
            last_rental_date = EXCLUDED.last_rental_date,
            total_paid_cents = EXCLUDED.total_paid_cents
            """
    num_rows = 0
    async with conn.cursor() as cur:
        for i in range(0, len(records), rows_per_chunk):
            rows_insert = records[i : i + rows_per_chunk]
            num_rows += len(rows_insert)
            await cur.executemany(query, rows_insert)

    logger.info(f"Number of rows upserted: {num_rows}")

async def write_watermark(conn,table_name,watermark):

    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Unsupported table: {table_name}")

    watermark_table = sql.Identifier(f"{table_name}_watermark")
    query = sql.SQL("""
    INSERT INTO {table}(source_table,watermark) VALUES(%s, %s) 
    ON CONFLICT(source_table) DO UPDATE 
    SET
    watermark = EXCLUDED.watermark
""").format(table=watermark_table)

    async with conn.cursor() as cur:
        await cur.execute(query,(table_name,watermark))
    
    logger.info(f"Watermark inserted for {table_name}: {watermark}")