import logging
from decimal import Decimal

import pandas as pd
import pytest

from exceptions.data_quality_exceptions import DataQualityError
from quality.data_quality import input_check, output_check
from transformation.transform import aggregate_dframe, amount_to_numeric

customers = [

        {"customer_id":1,"first_name":"Daniel","last_name":"Verna","email":"denielverna@eg.com"},
        {"customer_id":2,"first_name":"John","last_name":"Zuma","email":"johnzuma@eg.com"},
        {"customer_id":3,"first_name":"Fati","last_name":"Umar","email":"fatiumar@eg.com"},
        {"customer_id":4,"first_name":"Addo","last_name":"Barima","email":"addobarima@eg.com"},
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
        {"rental_id": 10, "rental_date": "2026-12-10 17:40:00", "customer_id": 4},
    ]

rentals_err = [
        {"rental_id": 1, "rental_date": "2026-12-01 10:15:00", "customer_id": 1},
        {"rental_id": 2, "rental_date": "2026-12-02 14:30:00", "customer_id": 1},
        {"rental_id": 3, "rental_date": "2026-12-03 09:05:00", "customer_id": 1},
        {"rental_id": 4, "rental_date": "2026-12-04 16:45:00", "customer_id": 1},
        {"rental_id": 5, "rental_date": "2026-12-05 11:20:00", "customer_id": 2},
        {"rental_id": 6, "rental_date": "2026-12-06 18:10:00", "customer_id": 2},
        {"rental_id": 7, "rental_date": "2026-12-07 13:50:00", "customer_id": 2},
        {"rental_id": 8, "rental_date": "2026-12-08 15:25:00", "customer_id": 3},
        {"rental_id": 9, "rental_date": "2026-12-09 12:00:00", "customer_id": 3},
        {"rental_id": 10, "rental_date": "2026-12-10 17:40:00", "customer_id": 7},
    ]


payments_err= [
        {"payment_id": 1, "customer_id": 1, "amount": Decimal("4.99"), "payment_date": "2026-12-01 10:16:00"},
        {"payment_id": 1, "customer_id": 1, "amount": Decimal("2.99"), "payment_date": "2026-12-02 14:32:00"},
        {"payment_id": 3, "customer_id": 1, "amount": Decimal("5.99"), "payment_date": "2026-12-03 09:07:00"},
        {"payment_id": 4, "customer_id": 1, "amount": Decimal("3.99"), "payment_date": "2026-12-04 16:47:00"},
        {"payment_id": 5, "customer_id": 2, "amount": Decimal("4.99"), "payment_date": "2026-12-05 11:22:00"},
        {"payment_id": 6, "customer_id": 2, "amount": Decimal("6.99"), "payment_date": "2026-12-06 18:12:00"},
        {"payment_id": 7, "customer_id": 2, "amount": Decimal("2.99"), "payment_date": "2026-12-07 13:52:00"},
        {"payment_id": 8, "customer_id": 3, "amount": Decimal("4.99"), "payment_date": "2026-12-08 15:27:00"},
        {"payment_id": 9, "customer_id": 3, "amount": Decimal("3.99"), "payment_date": "2026-12-09 12:02:00"},
        {"payment_id": 10, "customer_id": 3, "amount": Decimal("5.99"), "payment_date": "2026-12-10 17:42:00"},
    ]


payments= [
        {"payment_id": 1, "customer_id": 1, "amount": Decimal("4.99"), "payment_date": "2026-12-01 10:16:00"},
        {"payment_id": 2, "customer_id": 1, "amount": Decimal("2.99"), "payment_date": "2026-12-02 14:32:00"},
        {"payment_id": 3, "customer_id": 1, "amount": Decimal("5.99"), "payment_date": "2026-12-03 09:07:00"},
        {"payment_id": 4, "customer_id": 1, "amount": Decimal("3.99"), "payment_date": "2026-12-04 16:47:00"},
        {"payment_id": 5, "customer_id": 2, "amount": Decimal("4.99"), "payment_date": "2026-12-05 11:22:00"},
        {"payment_id": 6, "customer_id": 2, "amount": Decimal("6.99"), "payment_date": "2026-12-06 18:12:00"},
        {"payment_id": 7, "customer_id": 2, "amount": Decimal("2.99"), "payment_date": "2026-12-07 13:52:00"},
        {"payment_id": 8, "customer_id": 3, "amount": Decimal("4.99"), "payment_date": "2026-12-08 15:27:00"},
        {"payment_id": 9, "customer_id": 3, "amount": Decimal("3.99"), "payment_date": "2026-12-09 12:02:00"},
        {"payment_id": 10, "customer_id": 3, "amount": Decimal("5.99"), "payment_date": "2026-12-10 17:42:00"},
    ]

totals_err = [
    {"customer_id":1,"first_name":"Daniel","last_name":"Verna","email":"denielverna@eg.com",
        "rental_count":4,"last_rental_date":"2026-12-04 16:45:00","payment_count":4,
        "last_payment_date":"2026-12-04 16:47:00","total_paid_cents":1796},

    {"customer_id":2,"first_name":"John","last_name":"Zuma","email":"johnzuma@eg.com",
     "rental_count":2,"last_rental_date":"2026-12-07 13:50:00","payment_count":3,
    "last_payment_date":"2026-12-07 13:52:00","total_paid_cents":1497},

    {"customer_id":3,"first_name":"Fati","last_name":"Umar","email":"fatiumar@eg.com",
     "rental_count":2,"last_rental_date":"2026-12-09 12:00:00","payment_count":3,
             "last_payment_date":"2026-12-10 17:42:00","total_paid_cents":798},

    {"customer_id":4,"first_name":"Addo","last_name":"Barima","email":"addobarima@eg.com",
     "rental_count":1,"last_rental_date":"2026-12-10 17:40:00","payment_count":0,
             "last_payment_date":"","total_paid_cents":0},
]

totals = [
    {"customer_id":1,"first_name":"Daniel","last_name":"Verna","email":"denielverna@eg.com",
        "rental_count":4,"last_rental_date":"2026-12-04 16:45:00","payment_count":4,
        "last_payment_date":"2026-12-04 16:47:00","total_paid_cents":1796},

    {"customer_id":2,"first_name":"John","last_name":"Zuma","email":"johnzuma@eg.com",
     "rental_count":2,"last_rental_date":"2026-12-07 13:50:00","payment_count":3,
    "last_payment_date":"2026-12-07 13:52:00","total_paid_cents":1497},

    {"customer_id":3,"first_name":"Fati","last_name":"Umar","email":"fatiumar@eg.com",
     "rental_count":2,"last_rental_date":"2026-12-09 12:00:00","payment_count":3,
             "last_payment_date":"2026-12-10 17:42:00","total_paid_cents":1497},

    {"customer_id":4,"first_name":"Addo","last_name":"Barima","email":"addobarima@eg.com",
     "rental_count":1,"last_rental_date":"2026-12-10 17:40:00","payment_count":0,
             "last_payment_date":"","total_paid_cents":0},
]


totals_err_df = pd.DataFrame(totals_err)
totals_df = pd.DataFrame(totals)

customer_df =pd.DataFrame(customers)
customer_df.attrs["name"] = "customer dataframe"

rental_df = pd.DataFrame(rentals)
rental_df.attrs["name"] = "rental dataframe"

payment_df = pd.DataFrame(payments)
payment_df.attrs["name"] = "payment dataframe"

payment_err_df = pd.DataFrame(payments_err)
payment_err_df.attrs["name"] = "payment dataframe"

rental_err_df = pd.DataFrame(rentals_err)
rental_err_df.attrs["name"] = "rental dataframe"

dfs_err = [customer_df,rental_err_df,payment_err_df]
dfs_pass = [customer_df,rental_df,payment_df]

payment_df_int_cents = amount_to_numeric(payment_df,"amount")

# rental and payment dataframe parameters for aggragation
rental_agg_details = {"rental_count":("rental_id","count"),
                        "last_rental_date":("rental_date","max")}

payment_agg_details = {"total_paid_cents":("amount_cents","sum")}

#create aggregate dataframe
rental_agg_df = aggregate_dframe(rental_df,"customer_id",rental_agg_details)
payment_agg_df = aggregate_dframe(payment_df_int_cents,"customer_id",payment_agg_details)


def test__input_check_error(caplog):
    with caplog.at_level(logging.ERROR), pytest.raises(DataQualityError,match="7"):
        input_check(dfs_err)

    assert any("Number of duplicates" in r.getMessage() for r in caplog.records)


def test_input_check_pass():
    input_check(dfs_pass)


def test_output_check_err(caplog):

    with caplog.at_level(logging.ERROR), pytest.raises(DataQualityError):
        output_check(totals_err_df,[customer_df,rental_agg_df,payment_agg_df])

    assert any("total amount" in r.getMessage() for r in caplog.records)

def test_output_check_pass():
    output_check(totals_df,[customer_df,rental_agg_df,payment_agg_df])