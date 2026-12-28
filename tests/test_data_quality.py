from decimal import Decimal

import pandas as pd

from quality.data_quality import check_min_val, check_nulls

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
        {"rental_id": None, "rental_date": "2026-12-10 17:40:00", "customer_id": 7},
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

# totals_err = [
#     {"customer_id":1,"first_name":"Daniel","last_name":"Verna","email":"denielverna@eg.com",
#         "rental_count":4,"last_rental_date":"2026-12-04 16:45:00","payment_count":4,
#         "last_payment_date":"2026-12-04 16:47:00","total_paid_cents":1796},

#     {"customer_id":2,"first_name":"John","last_name":"Zuma","email":"johnzuma@eg.com",
#      "rental_count":2,"last_rental_date":"2026-12-07 13:50:00","payment_count":3,
#     "last_payment_date":"2026-12-07 13:52:00","total_paid_cents":1497},

#     {"customer_id":3,"first_name":"Fati","last_name":"Umar","email":"fatiumar@eg.com",
#      "rental_count":2,"last_rental_date":"2026-12-09 12:00:00","payment_count":3,
#              "last_payment_date":"2026-12-10 17:42:00","total_paid_cents":798},

#     {"customer_id":4,"first_name":"Addo","last_name":"Barima","email":"addobarima@eg.com",
#      "rental_count":1,"last_rental_date":"2026-12-10 17:40:00","payment_count":0,
#              "last_payment_date":"","total_paid_cents":0},
# ]

# totals = [
#     {"customer_id":1,"first_name":"Daniel","last_name":"Verna","email":"denielverna@eg.com",
#         "rental_count":4,"last_rental_date":"2026-12-04 16:45:00","payment_count":4,
#         "last_payment_date":"2026-12-04 16:47:00","total_paid_cents":1796},

#     {"customer_id":2,"first_name":"John","last_name":"Zuma","email":"johnzuma@eg.com",
#      "rental_count":2,"last_rental_date":"2026-12-07 13:50:00","payment_count":3,
#     "last_payment_date":"2026-12-07 13:52:00","total_paid_cents":1497},

#     {"customer_id":3,"first_name":"Fati","last_name":"Umar","email":"fatiumar@eg.com",
#      "rental_count":2,"last_rental_date":"2026-12-09 12:00:00","payment_count":3,
#              "last_payment_date":"2026-12-10 17:42:00","total_paid_cents":1497},

#     {"customer_id":4,"first_name":"Addo","last_name":"Barima","email":"addobarima@eg.com",
#      "rental_count":1,"last_rental_date":"2026-12-10 17:40:00","payment_count":0,
#              "last_payment_date":"","total_paid_cents":0},
# ]


# totals_err_df = pd.DataFrame(totals_err)
# totals_df = pd.DataFrame(totals)

customer_df =pd.DataFrame(customers)
customer_df.attrs["name"] = "customer"

rental_df = pd.DataFrame(rentals)
rental_df.attrs["name"] = "rental"

payment_df = pd.DataFrame(payments)
payment_df.attrs["name"] = "payment"

payment_err_df = pd.DataFrame(payments_err)
payment_err_df.attrs["name"] = "payment"

rental_err_df = pd.DataFrame(rentals_err)
rental_err_df.attrs["name"] = "rental"

def test_check_null_pass():

    result = check_nulls(customer_df,"customer_id")

    assert result["status"] == "PASSED"

def test_check_null_fail():

    result = check_nulls(rental_err_df,"rental_id")

    assert result["status"] == "FAILED"

def test_check_min_val_pass():

    result = check_min_val(payment_df,"amount",1.00)

    assert result["status"] == "PASSED"

def test_check_min_val_fail():

    result = check_min_val(payment_df,"amount",4.00)

    assert result["status"] == "FAILED"

