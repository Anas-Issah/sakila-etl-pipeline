import asyncio
import logging
import os
import time

from configuration.config import DatabaseManager
from extract.extract import get_customer, get_payment, get_rental
from load.load import upsert_summary
from transformation.transform import aggregate_dframe, amount_to_numeric, join_dframes

format = """
        %(asctime)s %(levelname)s %(name)s: %(message)s
"""

logging.basicConfig(level=logging.INFO,format=format)
logger = logging.getLogger(__name__)

async def main():

    

    

    try:
        logger.info("Starting pipeline")
        source = os.getenv("SOURCE_DB_NAME")

        source_db = DatabaseManager(source)
        destination_db = None
        await source_db.init_database()
        source_db_conn = source_db.get_db()  


        async with source_db_conn as conn:

            #create dataframes
            start_extrat = time.perf_counter()

            logger.info("Starting extraction")
            customer_df = await get_customer(conn)
            rental_df = await get_rental(conn)
            payment_df = await get_payment(conn)

            logger.info("Extraction finished in %.2fs",time.perf_counter() - start_extrat)

            # close source database
            await source_db.close_database()

            # profiling
            dfs = [customer_df, rental_df, payment_df]

            logger.info("Starting profiling")
            for df in dfs:
                logger.info("="* 10 + f" Profiling {df.attrs["name"]}"  + "=" * 10)
                cols = df.columns
                msg = ""
                for col in cols:
                    msg += f"    {col} = {df[col].isnull().sum()}"

                logger.info(f"Number of NULLs: {msg}")

                if df.attrs["name"] in ["rental dataframe","payment dataframe"]:
                    if df.attrs["name"] == "rental dataframe":
                        logger.info(f"Number of duplicates:{df.duplicated(subset=["rental_id"]).sum()}")
                        logger.info(f"First rental: {df["rental_date"].min()}")
                        logger.info(f"Last rental: {df["rental_date"].max()}")
                        
                    else:
                        logger.info(f"Number of duplicates:{df.duplicated(subset=["payment_id"]).sum()}")
                        logger.info(f"First payment: {df["payment_date"].min()}")
                        logger.info(f"Last payment: {df["payment_date"].max()}")
                        logger.info(f"Smallest amount: {df["amount"].min()}")
                        logger.info(f"Largest amount: {df["amount"].max()}")
                        logger.info(f"Payments where amount is zero: {df[df["amount"] == 0].count().iloc[0]}")
                else:
                    logger.info(f"Number of duplicates:{df.duplicated(subset=["customer_id"]).sum()}")

                shape = (df.shape)
                logger.info(f"Number of rows: {shape[0]}")
                logger.info(f"Number of columns: {shape[1]}")
            logger.info("Profiling complete")

            start_transform = time.perf_counter()
            logger.info("Starting transformation")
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
            dframes_to_join = [{"df":rental_agg_df,"on":"customer_id","how":"left"},
                               {"df":payment_agg_df,"on":"customer_id","how":"left"}]

            # list of columns to for NaNs and fill with 0s
            na_cols = ["rental_count","total_paid_cents"]

            #join dataframes
            summation_df = join_dframes(customer_df,na_cols,dframes_to_join)

            logger.info("Transformation finished in %.2fs", time.perf_counter() - start_transform)


        # connect to destination db
        destination = os.getenv("ANALYTICS_DB_NAME")
        destination_db = DatabaseManager(destination)
        await destination_db.init_database()
        destination_db_conn = destination_db.get_db()

        start_load = time.perf_counter()
        logger.info("Starting loading")
        async with destination_db_conn as conn:
            await upsert_summary(conn,summation_df,100)

        logger.info("Loading finished in %.2fs", time.perf_counter() - start_load)
        logger.info("Pipeline finished")

    except:
        logger.error("Error: Pipeline failed")
        raise
    finally:
        if destination_db:
            await destination_db.close_database()
    
         

if __name__ == "__main__":
    asyncio.run(main())
