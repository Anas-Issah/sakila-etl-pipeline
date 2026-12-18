from decimal import ROUND_HALF_UP, Decimal


def amount_to_numeric(dframe, column):

    dframe = dframe.copy()
    dframe["amount_cents"] = (
        dframe[column]
        .map(
            lambda d: int(
                (d * Decimal(100)).quantize(Decimal(1), rounding=ROUND_HALF_UP)
            )
        )
        .astype("int64")
    )

    dframe = dframe.drop(columns=[column])

    return dframe
