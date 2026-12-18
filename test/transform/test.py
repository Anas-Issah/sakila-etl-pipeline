
import pandas as pd

from transformation.transform import amount_to_numeric


def test_amount_to_numeric():

    data = [{"payment_id":1,"customer_id":3,"amount":32.12}]
    df = pd.DataFrame(data)

    new_df = amount_to_numeric(df,"amount")

    assert new_df.iloc[0,3] == 3212

