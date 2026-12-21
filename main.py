import asyncio
import os

from configuration.config import DatabaseManager
from extract.extract import get_customer, get_payment, get_rental
from transformation.transform import aggregate_dframe, amount_to_numeric, join_dframes


async def main():
    source = os.getenv("SOURCE_DB_NAME")
    db = DatabaseManager(source)

    await db.init_database()
    db_conn = db.get_db()

    try:
        async with db_conn as conn:

            #create data frames
            customer_df = await get_customer(conn)
            rental_df = await get_rental(conn)
            payment_df = await get_payment(conn)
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

            print(summation_df["customer_id"].count())
            print(summation_df["rental_count"].sum())
            print(summation_df["total_paid_cents"].sum())

            # d_frames = [customer_df, rental_df, payment_df]

            # print(type(payment_df["amount"].iloc[0]))
            # print(type(payment_df_int_cents["amount_cents"].iloc[0]))

            # for dframe in d_frames:
            #     columns = dframe.columns

            #     print(dframe.attrs["name"])

            #     print("="*10,"NULL COUNT PER COLUMN","="*10)
            #     print(dframe.isna().sum())

            #     print("="*10,"DUPLICATE COUNT IN ID COLUMN","="*10)
            #     for column in columns:
            #         if column.endswith("id"):
            #             print(f"{column}:{dframe.duplicated(column).sum()}")

            #     if dframe.attrs["name"] in ["rental dataframe","payment dataframe"]:
            #         print("="*10,"DATES","="*10)
            #         for column in columns:
            #             if column.endswith("date"):
            #                 print(f"Earliest:{dframe[column].min()}")
            #                 print(f"Latest:{dframe[column].max()}")

            #     if dframe.attrs["name"] == "payment dataframe":

            #         print("="*10,"NUMBER OF NEGATIVE AMOUNT","="*10)
            #         print((dframe["amount"] < 0).sum())

            #         print("="*10,"NUMBER OF ZERO AMOUNT","="*10)
            #         print((dframe["amount"] == 0).sum())

            #     print()
            #     del columns

    finally:
        await db.close_database()


if __name__ == "__main__":
    asyncio.run(main())
