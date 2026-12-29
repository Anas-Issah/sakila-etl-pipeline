from decimal import Decimal

import pandas as pd
import pytest


@pytest.fixture
def customer_df() -> pd.DataFrame:

    customer = [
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
    cust_df = pd.DataFrame(customer)
    cust_df.attrs["name"] = "customer"

    return cust_df


@pytest.fixture
def payment_df() -> pd.DataFrame:

    payment = [
        {
            "payment_id": 11,
            "customer_id": 2,
            "amount": Decimal("2.99"),
            "payment_date": "2026-12-07 13:52:00",
        },
        {
            "payment_id": 12,
            "customer_id": 3,
            "amount": Decimal("0.00"),
            "payment_date": "2027-01-08 15:27:00",
        },
        {
            "payment_id": 13,
            "customer_id": 3,
            "amount": Decimal("0.00"),
            "payment_date": "2027-01-09 12:02:00",
        },
        {
            "payment_id": None,
            "customer_id": 3,
            "amount": Decimal("0.00"),
            "payment_date": "2027-01-10 17:42:00",
        },
    ]
    payment_df = pd.DataFrame(payment)
    payment_df.attrs["name"] = "payment"

    return payment_df


@pytest.fixture
def rental_df() -> pd.DataFrame:

    rental = [
        {"rental_id": 6, "rental_date": "2026-12-06 18:10:00", "customer_id": 2},
        {"rental_id": 7, "rental_date": "2026-12-07 13:50:00", "customer_id": 2},
        {"rental_id": 8, "rental_date": "2026-12-08 15:25:00", "customer_id": 3},
        {"rental_id": 9, "rental_date": "2026-12-09 12:00:00", "customer_id": 3},
        {"rental_id": None, "rental_date": "2026-12-10 17:40:00", "customer_id": 7},
    ]
    rental_df = pd.DataFrame(rental)
    rental_df.attrs["name"] = "rental"

    return rental_df
