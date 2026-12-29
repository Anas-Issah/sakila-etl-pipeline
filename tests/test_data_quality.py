import logging
from functools import partial

import pytest

from exceptions.data_quality_exceptions import DataQualityError
from quality.data_quality import (
    check_min_val,
    check_nulls,
    check_val_count,
    checks_runner,
)


def test_check_null(customer_df):

    result = check_nulls(customer_df, "customer_id")

    assert result["status"] == "PASSED"


def test_check_null_error(rental_df):

    result = check_nulls(rental_df, "rental_id")

    assert result["status"] == "FAILED"


def test_check_min_val(payment_df):

    result = check_min_val(payment_df, "amount", 0.00)

    assert result["status"] == "PASSED"


def test_check_min_val_error(payment_df):

    result = check_min_val(payment_df, "amount", 4.00)

    assert result["status"] == "FAILED"


def test_checks_runner(customer_df, payment_df, caplog):

    checks = [
        ("nulls", partial(check_nulls, customer_df, "customer_id")),
        ("nulls", partial(check_nulls, payment_df, "payment_date")),
        ("min", partial(check_min_val, payment_df, "amount", 0.00)),
    ]

    with caplog.at_level(logging.INFO, logger="quality"):
        checks_runner(checks)

        assert any(
            record.levelname == "INFO"
            and "PASSED customer customer_id" in record.message
            for record in caplog.records
        )

        assert any(
            record.levelname == "INFO"
            and "3 passed with 0 warning(s), 0 failed" in record.message
            for record in caplog.records
        )


def test_checks_runner_error(customer_df, payment_df, rental_df, caplog):

    checks = [
        ("nulls", partial(check_nulls, customer_df, "customer_id")),
        ("nulls", partial(check_nulls, rental_df, "rental_id")),
        ("min", partial(check_min_val, payment_df, "amount", 0)),
        ("value count", partial(check_val_count, payment_df, "amount", 0, 3)),
    ]

    with caplog.at_level(logging.INFO, logger="quality"):
        with pytest.raises(DataQualityError, match="failed: rental"):
            checks_runner(checks)

        assert any(
            record.name == "quality.data_quality"
            and record.levelno == logging.WARNING
            and "2 payments have amount" in record.getMessage()
            for record in caplog.records
        )

        assert any(
            record.name == "quality.data_quality"
            and record.levelno == logging.ERROR
            and "FAILED rental rental_id" in record.getMessage()
            for record in caplog.records
        )

        assert any(
            record.name == "quality.data_quality"
            and record.levelno == logging.INFO
            and "3 passed with 1 warning(s), 1 failed" in record.getMessage()
            for record in caplog.records
        )


def test_warnings_dont_raise_dataqualityexception(payment_df, caplog):

    checks = [("warning", partial(check_val_count, payment_df, "amount", 0, 5))]

    with caplog.at_level(logging.INFO, logger="quality"):
        checks_runner(checks)

    assert any(
        record.name == "quality.data_quality"
        and record.levelno == logging.WARNING
        and "2 payments have amount 0" in record.getMessage()
        for record in caplog.records
    )

    assert any(
        record.name == "quality.data_quality"
        and record.levelno == logging.INFO
        and "1 passed with 1 warning(s), 0 failed" in record.getMessage()
        for record in caplog.records
    )


def test_checks_crash(customer_df, payment_df, caplog):

    def raise_val_error():
        raise ValueError("test value error")

    checks = [
        ("nulls", partial(check_nulls, customer_df, "customer_id")),
        ("nulls", partial(check_nulls, payment_df, "amount")),
        ("value error", partial(raise_val_error)),
        ("min", partial(check_min_val, payment_df, "amount", 0.00)),
    ]

    with (
        caplog.at_level(logging.INFO, logger="quality"),
        pytest.raises(DataQualityError, match="value error"),
    ):
        checks_runner(checks)

    assert any(
        record.levelname == "INFO" and "PASSED customer customer_id" in record.message
        for record in caplog.records
    )
    assert any(
        record.levelname == "ERROR"
        and "FAIL value error -> test value error" in record.message
        for record in caplog.records
    )

    assert any(
        record.levelname == "INFO"
        and "3 passed with 0 warning(s), 1 failed" in record.message
        for record in caplog.records
    )


def test_multiple_failures_single_run(customer_df, payment_df, caplog):

    checks = [
        ("payment null", partial(check_nulls, payment_df, "payment_id")),
        ("payment min", partial(check_min_val, payment_df, "amount", 1.99)),
        ("customer null", partial(check_nulls, customer_df, "customer_id")),
    ]

    with (
        caplog.at_level(logging.INFO, logger="quality"),
        pytest.raises(DataQualityError, match="payment payment_id,payment amount"),
    ):
        checks_runner(checks)

    assert any(
        record.levelname == "ERROR"
        and "FAILED payment payment_id(1 null(s))" in record.message
        for record in caplog.records
    )

    assert any(
        record.levelname == "ERROR"
        and "FAILED payment amount(0.00 as minimum value)" in record.message
        for record in caplog.records
    )

    assert any(
        record.levelname == "INFO"
        and "PASSED customer customer_id(0 null(s))" in record.message
        for record in caplog.records
    )

    assert any(
        record.levelname == "INFO"
        and "Checks completed: 1 passed with 0 warning(s), 2 failed" in record.message
        for record in caplog.records
    )
