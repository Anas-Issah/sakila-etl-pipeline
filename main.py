import os
import asyncio
from dotenv import load_dotenv

import pandas as pd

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


            d_frames = [customer_df,rental_df,payment_df]

            

            for dframe in d_frames:
                columns = dframe.columns

                print(dframe.attrs["name"])

                print("="*10,"NULL COUNT PER COLUMN","="*10)
                print(dframe.isna().sum())

                print("="*10,"DUPLICATE COUNT IN ID COLUMN","="*10)
                for column in columns:
                    if column.endswith("id"):
                        print(f"{column}:{dframe.duplicated(column).sum()}")

                print("="*10,"DATES","="*10)
                for column in columns:
                    if column.endswith("date"):
                        print(f"Earliest:{dframe[column].min()}")
                        print(f"Latest:{dframe[column].max()}")

                print("="*10,"NUMBER OF NEGATIVE AMOUNT","="*10)
                for column in columns:
                    if column == "amount":
                        print((dframe[column] < 0).sum())
                        
                        print("="*10,"NUMBER OF ZERO AMOUNT","="*10)
                        print((dframe[column] == 0).sum())

                print()

                del columns

    finally:
        await db.close_database()

if __name__ == "__main__":
    asyncio.run(main())
    

