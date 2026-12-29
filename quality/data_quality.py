import logging

from exceptions.data_quality_exceptions import DataQualityError

logger = logging.getLogger(__name__)


def not_empty(df):

    if not df.empty:
        details = df.shape
        return {
            "status": "PASSED",
            "level": "INFO",
            "check": "empty",
            "table": df.attrs["name"],
            "details": f"PASSED {df.attrs['name']} number of rows({details[0]}) number of column({details[1]})",
        }
    else:
        logger.info(df.empty)
        return {
            "status": "FAILED",
            "level": "ERROR",
            "check": "empty",
            "table": df.attrs["name"],
            "details": f"FAILED {df.attrs['name']} is empty",
        }


def check_nulls(df, col):

    num_rows = df[col].isnull().sum()

    if num_rows >= 1:
        return {
            "status": "FAILED",
            "level": "ERROR",
            "check": "nulls",
            "table": df.attrs["name"],
            "column": col,
            "details": f"FAILED {df.attrs['name']} {col}({num_rows} null(s))",
        }
    else:
        return {
            "status": "PASSED",
            "level": "INFO",
            "check": "nulls",
            "table": df.attrs["name"],
            "details": f"PASSED {df.attrs['name']} {col}({num_rows} null(s))",
        }


def check_unique(df, col):

    num_dups = df.duplicated(subset=[col]).sum()
    if num_dups >= 1:
        return {
            "status": "FAILED",
            "level": "ERROR",
            "check": "unique",
            "table": df.attrs["name"],
            "column": col,
            "details": f"FAILED {df.attrs['name']} {col}({num_dups} duplicate(s))",
        }
    else:
        return {
            "status": "PASSED",
            "level": "INFO",
            "check": "unique",
            "table": df.attrs["name"],
            "details": f"PASSED {df.attrs['name']} {col}({num_dups} duplicate(s))",
        }


def check_min_val(df, col, lim):

    min_val = df[col].min()
    if min_val >= lim:
        return {
            "status": "PASSED",
            "level": "INFO",
            "check": "min value",
            "table": df.attrs["name"],
            "details": f"PASSED {df.attrs['name']} {col}({min_val} as minimum value)",
        }
    else:
        return {
            "status": "FAILED",
            "level": "ERROR",
            "check": "min value",
            "table": df.attrs["name"],
            "column": col,
            "details": f"FAILED {df.attrs['name']} {col}({min_val} as minimum value)",
        }


def check_val_count(df, col, val, threshold):

    val_count = df[df[col] == 0].count().iloc[0]

    if val <= threshold:
        return {
            "status": "PASSED",
            "level": "WARNING",
            "check": f"{col} count",
            "table": df.attrs["name"],
            "details": f"{val_count} {df.attrs['name']}s have {col} {val} (accepted, see data_notes.md)",
        }
    else:
        return {
            "status": "FAILED",
            "level": "ERROR",
            "check": f"{col} count",
            "table": df.attrs["name"],
            "column": col,
            "details": f"{df.attrs['name']} {col} have {val_count} {val}s",
        }


def check_referenced_col(parent, child, col):

    parent_vals = parent[col].values
    child_vals = child[col].tolist()
    non_referenced_vals = []

    for val in child_vals:
        if val not in parent_vals:
            non_referenced_vals.append(val)

    if not non_referenced_vals:
        return {
            "status": "PASSED",
            "level": "INFO",
            "check": "reference",
            "table": (child.attrs["name"]),
            "details": f"PASSED all values in {child.attrs['name']} ({col})"
            + f" are present in {parent.attrs['name']} ({col})",
        }
    else:
        return {
            "status": "FAILED",
            "level": "ERROR",
            "check": "reference",
            "table": (child.attrs["name"]),
            "column": col,
            "details": f"FAILED {len(non_referenced_vals)} in {child.attrs['name']} "
            + f"({col}) is/are not present in {parent.attrs['name']} ({col})",
        }


def check_totals_sum(df_first, df_second, col_first, col_second):

    sum_first = df_first[col_first].sum()
    sum_second = df_second[col_second].sum()

    if sum_first != sum_second:
        return {
            "status": "FAILED",
            "level": "ERROR",
            "check": "totals",
            "table": f"{df_first.attrs['name']} {col_first} vs {df_second.attrs['name']} {col_second}",
            "details": f"FAILED {df_first.attrs['name']} ({col_first}) {sum_first} != "
            + f" {df_second.attrs['name']} ({col_second}) {sum_second} (difference {abs(sum_first - sum_second)})",
        }
    else:
        return {
            "status": "PASSED",
            "level": "INFO",
            "check": "totals",
            "table": f"{df_first.attrs['name']} {col_first} vs {df_second.attrs['name']} {col_second}",
            "details": f"PASSED {df_first.attrs['name']} ({col_first}) {sum_first} = "
            + f" {df_second.attrs['name']} ({col_second}) {sum_second} ",
        }


def check_total_count(df_first, df_second, col_first, col_second):

    count_first = df_first[col_first].count()
    count_second = df_second[col_second].count()

    if count_first != count_second:
        return {
            "status": "FAILED",
            "level": "ERROR",
            "check": "totals",
            "table": f"{df_first.attrs['name']} {col_first} vs {df_second.attrs['name']} {col_second}",
            "details": f"ERROR FAILED {df_first.attrs['name']} ({col_first}) {count_first} != "
            + f" {df_second.attrs['name']} ({col_second}) {count_second} (difference{abs(count_first - count_second)})",
        }
    else:
        return {
            "status": "PASSED",
            "level": "INFO",
            "check": "totals",
            "table": f"{df_first.attrs['name']} {col_first} vs {df_second.attrs['name']} {col_second}",
            "details": f"PASSED {df_first.attrs['name']} ({col_first}) {count_first} = "
            + f" {df_second.attrs['name']} ({col_second}) {count_second} ",
        }


def checks_runner(checks: list):

    failed_checks = []
    passed_checks_count = 0
    warnings_count = 0

    for name, run_check in checks:
        try:
            results = run_check()
            if results["status"] == "PASSED":
                passed_checks_count += 1
                if results["level"] == "INFO":
                    logger.info(f"{results['details']}")
                else:
                    warnings_count += 1
                    logger.warning(results["details"])
            else:
                try:
                    col = results["column"]
                except KeyError:
                    col = ""

                failed_checks.append(results["table"] + f" {col}")
                logger.error(results["details"])

        except Exception as exc:  # noqa: BLE001 - checks returns status
            failed_checks.append(name)
            logger.error(f"FAIL {name} -> {exc}")

    if failed_checks:
        logger.info(
            f"Checks completed: {passed_checks_count} passed with {warnings_count} warning(s), {len(failed_checks)} failed"
        )

        raise DataQualityError(
            f"{len(failed_checks)} check(s) failed: {','.join(failed_checks)}."
        )
    else:
        logger.info(
            f"Checks completed: {passed_checks_count} passed with {warnings_count} warning(s), {len(failed_checks)} failed"
        )
