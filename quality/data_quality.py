import logging

from exceptions.data_quality_exceptions import DataQualityError

logger = logging.getLogger(__name__)

def input_check(dfs:list):

    err_msg = ""

    for df in dfs:

        if df.attrs["name"] == "customer dataframe":
            customer_ids = df["customer_id"].values

        logger.info("="* 10 + f" Profiling {df.attrs["name"]}"  + "=" * 10)
        cols = df.columns
        null_msg = ""

        for col in cols:

            null_msg += f"    {col} = {df[col].isnull().sum()}"

        logger.info(f"Number of NULLs: {null_msg}")

        if df.attrs["name"] in ["rental dataframe","payment dataframe"]:
            if df.attrs["name"] == "rental dataframe":
                rental_customer_ids = set(df["customer_id"].tolist())
                
                num_duplicates = df.duplicated(subset=["rental_id"]).sum()
                if num_duplicates > 0:
                    err_msg += f"Number of duplicates:{df.attrs["name"]} - {num_duplicates}\n"
                    logger.error(f"Number of duplicates:{num_duplicates}")
         
                logger.info(f"First rental: {df["rental_date"].min()}")
                logger.info(f"Last rental: {df["rental_date"].max()}")
                
            else:
                payment_customer_ids = set(df["customer_id"].tolist())
                num_duplicates = df.duplicated(subset=["payment_id"]).sum()
                if num_duplicates > 0:
                    err_msg += f"Number of duplicates:{df.attrs["name"]} - {num_duplicates}\n"
                    logger.error(f"Number of duplicates:{num_duplicates}")
        
                logger.info(f"First payment: {df["payment_date"].min()}")
                logger.info(f"Last payment: {df["payment_date"].max()}")

                min_amount = df["amount"].min()
                if min_amount < 0:
                    err_msg += f"{df.attrs["name"]} contains a negative amount"
                    logger.error(f"{df.attrs["name"]} contains a negative amount")

                logger.info(f"Smallest amount: {df["amount"].min()}")
                logger.info(f"Largest amount: {df["amount"].max()}")

                num_zero = df[df["amount"] == 0].count().iloc[0]
                if num_zero > 0:
                    logger.warning(f"Payments where amount is zero: {num_zero}")

        else:
            num_duplicates = df.duplicated(subset=["customer_id"]).sum()
            if num_duplicates > 0:
                err_msg += f"Number of duplicates:{df.attrs["name"]} - {num_duplicates}\n"
                logger.error(f"Number of duplicates:{num_duplicates}")
    

        shape = (df.shape)
        logger.info(f"Number of rows: {shape[0]}")
        logger.info(f"Number of columns: {shape[1]}")

    for r_id in rental_customer_ids:
        if r_id not in customer_ids:
            err_msg += f"customer id {r_id} in rental not referenced in customer"

    for id in payment_customer_ids:
        if id not in customer_ids:
            err_msg += f"customer id {id} rental not referenced in customer"
            
    if err_msg != "":
        raise DataQualityError(err_msg)


def output_check(totals_df,dfs:list):

    err_msg = ""

    for df in dfs:
        
        if df.attrs["name"] == "customer dataframe" and (totals_df["customer_id"].count() 
                                                         != df["customer_id"].count()):
                msg = "customer count in totals dont match customer count in customer."
                err_msg += msg + "\n"
                logger.error(msg)

        elif df.attrs["name"] == "rentals dataframe" and (totals_df["rental_count"].sum() != 
                                                          df["rental_id"].count()):
                msg = "rental count in totals dont match rental count in rental."
                err_msg += msg + "\n"
                logger.error(msg)

        elif df.attrs["name"] == "payment dataframe" and (totals_df["total_paid_cents"].sum()
                                                           != df["total_paid_cents"].sum()):
                msg = "total amount in totals dont match total amount in payment."
                err_msg += msg + "\n"
                logger.error(msg)
   
    if err_msg != "":
        raise DataQualityError(err_msg)
    else:
        logger.info("Reconciliation passed!")
        