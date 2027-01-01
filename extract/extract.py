import logging

import pandas as pd
import psycopg
from psycopg import sql

from load.load import convert_val

logger = logging.getLogger(__name__)

ALLOWED_TABLES = {"customer","rental","payment"}

async def get_customer(since:None,conn) -> pd.DataFrame:

    query = "SELECT customer_id, first_name,last_name,email,last_update FROM customer "
    try:
        async with conn.cursor() as cur:
            if since:
                query += "WHERE last_update > %s "
                await cur.execute(query,(since,))
                customers = await cur.fetchall()

            else:
                await cur.execute(query)
                customers = await cur.fetchall()

    except psycopg.Error:
        logger.exception("Psycopg error in get_customer")
        raise
    
    

    results = [
        {
            cur.description[0].name: customer[0],
            cur.description[1].name: customer[1],
            cur.description[2].name: customer[2],
            cur.description[3].name: customer[3],
            cur.description[4].name: customer[4]
        }
        for customer in customers
    ]

    df = pd.DataFrame(results)
    df.attrs["name"] = "customer"

    num_row = len(results)
    logger.info(f"Extracted {num_row} rows from customer")

    return df


async def get_rental(since,conn) -> pd.DataFrame:

    query = "SELECT rental_id,rental_date,customer_id ,last_update "
    query += "FROM rental "
    try:
        async with conn.cursor() as cur:
            if since:
                query += "WHERE last_update > %s "
                await cur.execute(query,(since,))
                rentals = await cur.fetchall()

            else:
                await cur.execute(query)
                rentals = await cur.fetchall()

    except psycopg.Error:
        logger.exception("Psycopg error in get_rental")
        raise
    
    

    results = [
        {
            cur.description[0].name: rental[0],
            cur.description[1].name: rental[1],
            cur.description[2].name: rental[2],
            cur.description[3].name: rental[3]
        }
        for rental in rentals
    ]

    df = pd.DataFrame(results)
    df.attrs["name"] = "rental"

    num_row = len(results)
    logger.info(f"Extracted {num_row} rows from rental")

    return df


async def get_payment(since,conn) -> pd.DataFrame:

    query = "SELECT payment_id,customer_id,amount,payment_date FROM payment "

    try:
        async with conn.cursor() as cur:
            if since:
                query += "WHERE payment_id > %s "
                await cur.execute(query,(since,))
                payments = await cur.fetchall()

            else:
                await cur.execute(query)
                payments = await cur.fetchall()

    except psycopg.Error:
        logger.exception("Psycopg error in get_payment")
        raise

    results = [
        {
            cur.description[0].name: payment[0],
            cur.description[1].name: payment[1],
            cur.description[2].name: payment[2],
            cur.description[3].name: payment[3],
        }
        for payment in payments
    ]

    df = pd.DataFrame(results)
    df.attrs["name"] = "payment"

    num_row = len(results)
    logger.info(f"Extracted {num_row} rows from payment")

    return df

async def read_watermark(conn,table_name):

    if table_name not in ALLOWED_TABLES:
        raise ValueError("Unsupported table name: {table_name}")

    watermark_table = sql.Identifier(f"{table_name}_watermark") 
    query = sql.SQL(
        """
            SELECT watermark FROM {table}
        """
    ).format(table=watermark_table)

    async with conn.cursor() as cur:
        await cur.execute(query)
        result =  await cur.fetchone()

    return result[0]

def get_watermark(df,col):

    watermark = df[col].max()

    return convert_val(watermark)
