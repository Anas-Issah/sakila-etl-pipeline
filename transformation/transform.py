import logging
from decimal import ROUND_HALF_UP, Decimal

logger = logging.getLogger(__name__)


def amount_to_numeric(df, column):

    df_copy = df.copy()

    df_copy["amount_cents"] = (
        df_copy[column]
        .map(
            lambda d: int(
                (d * Decimal(100)).quantize(Decimal(1), rounding=ROUND_HALF_UP)
            )
        )
        .astype("int64")
    )

    df_copy = df_copy.drop(columns=[column])

    return df_copy


def aggregate_dframe(df, agg_col: str, agg_details: dict):

    agg_df = df.groupby(agg_col, as_index=False).agg(**agg_details)

    if df.attrs["name"]:
        agg_df.attrs["name"] = df.attrs["name"]

    return agg_df


def join_dframes(df, na_cols: list, merge_df_and_params):

    totals_df = df.merge(
        merge_df_and_params[0]["df"],
        on=merge_df_and_params[0]["on"],
        how=merge_df_and_params[0]["how"],
    )

    if len(merge_df_and_params) > 1:
        for n in range(1, len(merge_df_and_params)):
            for dframe in merge_df_and_params[1:]:
                totals_df = totals_df.merge(
                    merge_df_and_params[n]["df"],
                    on=merge_df_and_params[n]["on"],
                    how=merge_df_and_params[n]["how"],
                )

    totals_df[na_cols] = totals_df[na_cols].fillna(0).astype(int)

    dfs = [df.attrs["name"]]

    for d in merge_df_and_params:
        dfs.append(d["df"].attrs["name"])

    logger.info(f"{len(merge_df_and_params) + 1} dataframes joined - {dfs}")
    logger.info(f"Number of rows after join:{totals_df.iloc[:, 1].count()}")

    totals_df.attrs["name"] = "totals"
    return totals_df


def drop_col(df,col:str):

    try:
        df = df.drop(columns=col)

    except KeyError:
        logger.exception(f"KeyError: {df.attrs["name"]} ({col})")
        raise 


def collect_affected_customer_ids(
        customer_df,
        rental_df,
        payment_df
):

    customer_ids : set[int] = set()

    for df in (customer_df,rental_df,payment_df):
        if  df.empty:
            logger.info("Empty dataframe: %s",df.attrs.get("name","unknown"))
            continue

        if "customer_id" not in df.columns:
            raise ValueError(f"customer_id missing from {df.attrs.get("name","unknown")}")

        series = df["customer_id"].dropna()
        for value in series:
            customer_ids.add(int(value))

    return sorted(customer_ids)