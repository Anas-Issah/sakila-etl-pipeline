import logging

import pandas as pd

logger = logging.getLogger(__name__)

async def get_customer(conn):

    query = "SELECT customer_id, first_name,last_name,email FROM customer "
    query += "ORDER BY customer_id DESC"

    async with conn.cursor() as cur:
        await cur.execute(query)

        customers = await cur.fetchall()

        results = [
            {
                cur.description[0].name: customer[0],
                cur.description[1].name: customer[1],
                cur.description[2].name: customer[2],
                cur.description[3].name: customer[3],
            }
            for customer in customers
        ]

    df = pd.DataFrame(results)
    df.attrs["name"] = "customer dataframe"

    num_row = len(results)
    logger.info(f"EXtracted {num_row} rows from customer")

    return df


async def get_rental(conn):

    query = "SELECT rental_id,rental_date,customer_id "
    query += "FROM rental "
    query += "ORDER BY rental_id DESC"

    async with conn.cursor() as cur:
        await cur.execute(query)

        rentals = await cur.fetchall()

        results = [
            {
                cur.description[0].name: rental[0],
                cur.description[1].name: rental[1],
                cur.description[2].name: rental[2],
            }
            for rental in rentals
        ]

    df = pd.DataFrame(results)
    df.attrs["name"] = "rental dataframe"
    
    num_row = len(results)
    logger.info(f"EXtracted {num_row} rows from rental")

    return df


async def get_payment(conn):

    query = "SELECT payment_id,customer_id,amount,payment_date "
    query += "FROM payment "
    query += "ORDER BY payment_id DESC"

    async with conn.cursor() as cur:
        await cur.execute(query)

        payments = await cur.fetchall()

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
    df.attrs["name"] = "payment dataframe"

    num_row = len(results)
    logger.info(f"EXtracted {num_row} rows from payment")

    return df
