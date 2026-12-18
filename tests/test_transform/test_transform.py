from decimal import Decimal

import pandas as pd

from transformation.transform import amount_to_numeric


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
