import os
import asyncio
from dotenv import load_dotenv

from configuration.config import DatabaseManager
from extract.extract import get_customer,get_rental,get_payment

async def main():
    source = os.getenv("SOURCE_DB_NAME")
    db = DatabaseManager(source)

    await db.init_database()
    db_conn = db.get_db()

    try:
        async with db_conn as conn:
            customer_df = await get_customer(conn)
            rental_df = await get_rental(conn)
            payment_df = await get_payment(conn)

            print(customer_df.head())



    finally:
        await db.close_database()

if __name__ == "__main__":
    asyncio.run(main())
    

