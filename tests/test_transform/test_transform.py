from decimal import Decimal

import pandas as pd

from transformation.transform import aggregate_dframe, amount_to_numeric, join_dframes


def test_amount_to_numeric():

    data = [
        {"payment_id": 1, "customer_id": 3, "amount": Decimal("32.12")},
        {"payment_id": 2, "customer_id": 5, "amount": Decimal("0.00")},
        {"payment_id": 3, "customer_id": 6, "amount": Decimal("4.99")},
    ]

    df = pd.DataFrame(data)
    initial_columns = list(df.columns)

    new_df = amount_to_numeric(df, "amount")

    assert new_df["amount_cents"].iloc[0] == 3212
    assert new_df["amount_cents"].iloc[1] == 0
    assert new_df["amount_cents"].iloc[2] == 499
    assert pd.api.types.is_integer_dtype(new_df["amount_cents"].dtype)
    assert "amount" not in new_df.columns
    assert initial_columns == list(df.columns)


def test_aggregate_dframe():

    payments = [
        {
            "payment_id": 1,
            "customer_id": 1,
            "amount": Decimal("4.99"),
            "payment_date": "2026-12-01 10:16:00",
        },
        {
            "payment_id": 2,
            "customer_id": 1,
            "amount": Decimal("2.99"),
            "payment_date": "2026-12-02 14:32:00",
        },
        {
            "payment_id": 3,
            "customer_id": 1,
            "amount": Decimal("5.99"),
            "payment_date": "2026-12-03 09:07:00",
        },
        {
            "payment_id": 4,
            "customer_id": 1,
            "amount": Decimal("3.99"),
            "payment_date": "2026-12-04 16:47:00",
        },
        {
            "payment_id": 5,
            "customer_id": 2,
            "amount": Decimal("4.99"),
            "payment_date": "2026-12-05 11:22:00",
        },
        {
            "payment_id": 6,
            "customer_id": 2,
            "amount": Decimal("6.99"),
            "payment_date": "2026-12-06 18:12:00",
        },
        {
            "payment_id": 7,
            "customer_id": 2,
            "amount": Decimal("2.99"),
            "payment_date": "2026-12-07 13:52:00",
        },
        {
            "payment_id": 8,
            "customer_id": 3,
            "amount": Decimal("4.99"),
            "payment_date": "2026-12-08 15:27:00",
        },
        {
            "payment_id": 9,
            "customer_id": 3,
            "amount": Decimal("3.99"),
            "payment_date": "2026-12-09 12:02:00",
        },
        {
            "payment_id": 10,
            "customer_id": 3,
            "amount": Decimal("5.99"),
            "payment_date": "2026-12-10 17:42:00",
        },
    ]

    df = pd.DataFrame(payments)
    df_integer_cents = amount_to_numeric(df, "amount")

    assert pd.api.types.is_integer_dtype(df_integer_cents["amount_cents"].dtype)


def test_join_dframes():

    customers = [
        {
            "customer_id": 1,
            "first_name": "Daniel",
            "last_name": "Verna",
            "email": "denielverna@eg.com",
        },
        {
            "customer_id": 2,
            "first_name": "John",
            "last_name": "Zuma",
            "email": "johnzuma@eg.com",
        },
        {
            "customer_id": 3,
            "first_name": "Fati",
            "last_name": "Umar",
            "email": "fatiumar@eg.com",
        },
        {
            "customer_id": 4,
            "first_name": "Addo",
            "last_name": "Barima",
            "email": "addobarima@eg.com",
        },
    ]

    rentals = [
        {"rental_id": 1, "rental_date": "2026-12-01 10:15:00", "customer_id": 1},
        {"rental_id": 2, "rental_date": "2026-12-02 14:30:00", "customer_id": 1},
        {"rental_id": 3, "rental_date": "2026-12-03 09:05:00", "customer_id": 1},
        {"rental_id": 4, "rental_date": "2026-12-04 16:45:00", "customer_id": 1},
        {"rental_id": 5, "rental_date": "2026-12-05 11:20:00", "customer_id": 2},
        {"rental_id": 6, "rental_date": "2026-12-06 18:10:00", "customer_id": 2},
        {"rental_id": 7, "rental_date": "2026-12-07 13:50:00", "customer_id": 2},
        {"rental_id": 8, "rental_date": "2026-12-08 15:25:00", "customer_id": 3},
        {"rental_id": 9, "rental_date": "2026-12-09 12:00:00", "customer_id": 3},
        {"rental_id": 10, "rental_date": "2026-12-10 17:40:00", "customer_id": 3},
    ]

    payments = [
        {
            "payment_id": 1,
            "customer_id": 1,
            "amount": Decimal("4.99"),
            "payment_date": "2026-12-01 10:16:00",
        },
        {
            "payment_id": 2,
            "customer_id": 1,
            "amount": Decimal("2.99"),
            "payment_date": "2026-12-02 14:32:00",
        },
        {
            "payment_id": 3,
            "customer_id": 1,
            "amount": Decimal("5.99"),
            "payment_date": "2026-12-03 09:07:00",
        },
        {
            "payment_id": 4,
            "customer_id": 1,
            "amount": Decimal("3.99"),
            "payment_date": "2026-12-04 16:47:00",
        },
        {
            "payment_id": 5,
            "customer_id": 2,
            "amount": Decimal("4.99"),
            "payment_date": "2026-12-05 11:22:00",
        },
        {
            "payment_id": 6,
            "customer_id": 2,
            "amount": Decimal("6.99"),
            "payment_date": "2026-12-06 18:12:00",
        },
        {
            "payment_id": 7,
            "customer_id": 2,
            "amount": Decimal("2.99"),
            "payment_date": "2026-12-07 13:52:00",
        },
        {
            "payment_id": 8,
            "customer_id": 3,
            "amount": Decimal("4.99"),
            "payment_date": "2026-12-08 15:27:00",
        },
        {
            "payment_id": 9,
            "customer_id": 3,
            "amount": Decimal("3.99"),
            "payment_date": "2026-12-09 12:02:00",
        },
        {
            "payment_id": 10,
            "customer_id": 3,
            "amount": Decimal("5.99"),
            "payment_date": "2026-12-10 17:42:00",
        },
    ]

    customer_df = pd.DataFrame(customers)
    customer_df.attrs["name"] = "customer dataframe"

    rentals_df = pd.DataFrame(rentals)
    rentals_df.attrs["name"] = "rental dataframe"

    payments_df = pd.DataFrame(payments)
    payments_df.attrs["name"] = "payment dataframe"

    payment_integer_cents = amount_to_numeric(payments_df, "amount")

    rental_agg_details = {
        "rental_count": ("rental_id", "count"),
        "last_rental_date": ("rental_date", "max"),
    }

    payment_agg_details = {"total_paid_cents": ("amount_cents", "sum")}

    rental_agg_df = aggregate_dframe(rentals_df, "customer_id", rental_agg_details)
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
