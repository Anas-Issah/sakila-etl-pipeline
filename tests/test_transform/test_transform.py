import logging

import pandas as pd
import pytest

from transformation.transform import (
    aggregate_dframe,
    amount_to_numeric,
    collect_affected_customer_ids,
    join_dframes,
)


def test_amount_to_numeric(payment_df):

    initial_columns = list(payment_df.columns)

    new_df = amount_to_numeric(payment_df, "amount")

    assert new_df["amount_cents"].iloc[0] == 299
    assert new_df["amount_cents"].iloc[1] == 0
    assert new_df["amount_cents"].iloc[2] == 0
    assert pd.api.types.is_integer_dtype(new_df["amount_cents"].dtype)
    assert "amount" not in new_df.columns
    assert initial_columns == list(payment_df.columns)


def test_aggregate_dframe(payment_df):

    df_integer_cents = amount_to_numeric(payment_df, "amount")

    assert pd.api.types.is_integer_dtype(df_integer_cents["amount_cents"].dtype)


def test_join_dframes(customer_df,rental_df,payment_df):

    payment_integer_cents = amount_to_numeric(payment_df, "amount")

    rental_agg_details = {
        "rental_count": ("rental_id", "count"),
        "last_rental_date": ("rental_date", "max"),
    }

    payment_agg_details = {"total_paid_cents": ("amount_cents", "sum")}

    rental_agg_df = aggregate_dframe(rental_df, "customer_id", rental_agg_details)
    payment_agg_df = aggregate_dframe(
        payment_integer_cents, "customer_id", payment_agg_details
    )

    dframes_to_join = [
        {"df": rental_agg_df, "on": "customer_id", "how": "left"},
        {"df": payment_agg_df, "on": "customer_id", "how": "left"},
    ]

    na_cols = ["rental_count", "total_paid_cents"]
    summation_df = join_dframes(customer_df, na_cols, dframes_to_join)

    assert summation_df["customer_id"].count() == 4
    assert summation_df.duplicated("customer_id").sum() == 0
    assert pd.api.types.is_integer_dtype(summation_df["total_paid_cents"].dtype)
    assert pd.api.types.is_integer_dtype(summation_df["rental_count"].dtype)


def test_collect_affected_customer_ids_dfs_empty(customer_df,rental_df,payment_df):

    customer_df = customer_df.iloc[0:0]
    payment_df = payment_df.iloc[0:0]
    rental_df = rental_df.iloc[0:0]

    customer_ids = collect_affected_customer_ids(customer_df,payment_df,rental_df)

    assert customer_ids == []

def test_collect_affected_customer_ids_2_dfs_empty(customer_df,rental_df,payment_df):

    customer_df = customer_df.iloc[0:0]
    payment_df = payment_df.iloc[0:0]
    

    customer_ids = collect_affected_customer_ids(customer_df,rental_df,payment_df)

    assert customer_ids == [2,3,7]

def test_collect_affected_customer_ids_customer_id_in_multiple_dfs(customer_df,rental_df,payment_df):

    customer_ids = collect_affected_customer_ids(customer_df,payment_df,rental_df)

    assert customer_ids == [1,2,3,4,7]

def test_collect_affected_customer_ids_error(customer_df,rental_df,payment_df,caplog):

    payment_df = payment_df.drop(columns=["customer_id"])

    with(
        caplog.at_level(level=logging.ERROR,logger="transform"),
        pytest.raises(ValueError, match="customer_id missing from payment")
                
    ):

            collect_affected_customer_ids(customer_df,rental_df,payment_df)

            