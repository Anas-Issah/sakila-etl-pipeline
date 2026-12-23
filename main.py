import asyncio
import os
import pandas as pd
import numpy as np

from configuration.config import DatabaseManager
from extract.extract import get_customer, get_payment, get_rental
from transformation.transform import aggregate_dframe, amount_to_numeric, join_dframes
from load.load import upsert_summary, convert_val


async def main():
    source = os.getenv("SOURCE_DB_NAME")
    destination = os.getenv("ANALYTICS_DB_NAME")

    source_db = DatabaseManager(source)
    await source_db.init_database()
    source_db_conn = source_db.get_db()  

    destination_db = DatabaseManager(destination)
    

    try:
        

        async with source_db_conn as conn:

            #create data frames
            customer_df = await get_customer(conn)
            rental_df = await get_rental(conn)
            payment_df = await get_payment(conn)

            # close source database
            await source_db.close_database()

            # convert amount integer cents
            payment_df_int_cents = amount_to_numeric(payment_df, "amount")

            
        
            # rental and payment dataframe parameters for aggragation
            rental_agg_details = {"rental_count":("rental_id","count"),
                                    "last_rental_date":("rental_date","max")}

            payment_agg_details = {"total_paid_cents":("amount_cents","sum")}

            #create aggregate dataframe
            rental_agg_df = aggregate_dframe(rental_df,"customer_id",rental_agg_details)
            payment_agg_df = aggregate_dframe(payment_df_int_cents,"customer_id",payment_agg_details)

            #list of dictionaries of dataframes and their merge parameters
            dframes_to_join = [{"dframe":rental_agg_df,"on":"customer_id","how":"left"},
                               {"dframe":payment_agg_df,"on":"customer_id","how":"left"}]

            # list of columns to for NaNs and fill with 0s
            na_cols = ["rental_count","total_paid_cents"]

            #join dataframes
            summation_df = join_dframes(customer_df,na_cols,dframes_to_join)

        # connect to destination db
        await destination_db.init_database()
        destination_db_conn = destination_db.get_db()

        async with destination_db_conn as conn:
            await upsert_summary(conn,summation_df,100)


    finally:
        await destination_db.close_database()
    
         

if __name__ == "__main__":
    asyncio.run(main())
