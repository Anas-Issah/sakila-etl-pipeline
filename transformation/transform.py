def amount_to_numeric(dframe,column):

    dframe["amount_cents"] = (dframe[column].astype(float) * 
                                                100).round().astype("int64")
    return dframe