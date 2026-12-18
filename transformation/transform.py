from decimal import Decimal, ROUND_HALF_UP 

def amount_to_numeric(dframe,column):

    dframe["amount_cents"] = (
        dframe[column].map(
            lambda d: int(
                (d * Decimal("100")).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
            )
        ).astype("int64"))
    
    return dframe