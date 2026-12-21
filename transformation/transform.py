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


def aggregate_dframe(dframe,agg_col:str,agg_details:dict):

  
    agg_dframe = dframe.groupby(agg_col,as_index=False).agg(**agg_details)

    return agg_dframe


def join_dframes(dframe,na_cols:list,merge_df_and_params):

    summation_dframe = dframe.merge(merge_df_and_params[0]["dframe"],on=merge_df_and_params[0]["on"],
                                    how=merge_df_and_params[0]["how"])
                      
    if len(merge_df_and_params) > 1:
        for n in range(1,len(merge_df_and_params)):
            for df in merge_df_and_params[1:]:
                summation_dframe = summation_dframe.merge(merge_df_and_params[n]["dframe"],
                                                    on=merge_df_and_params[n]["on"],
                                                    how=merge_df_and_params[n]["how"])
        
    summation_dframe[na_cols] = summation_dframe[na_cols].fillna(0).astype(int)

    return summation_dframe
