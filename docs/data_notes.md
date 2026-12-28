##EXTRACTED DATA PROFILING
source: Sakila database. Profiled on December 18, 2026.

## Payment dates do not overlap rental dates

- **Observation:** Rentals run from May 2005 to February 2006, but payments run from February to May 2007.
- **Evidence:** minimum and maximum dates from extracted payment and rental tables
  - rental: Earliest: 2005-05-24 22:53:30, Latest: 2006-02-14 15:16:03
  - payment: Earliest: 2007-02-14 21:21:59.996577, Latest: 2007-05-14 13:44:29.996577    
- **Impact:** monthly revenue built from `payment_date` shows 2007 months, while rental activity is in 2005 to 2006. The two cannot be compared by date.
- **Decision:** use `rental_date` for rental activity and `payment_date` for revenue timing, and do not infer one from the other. Payments link to rentals through `rental_id` (not extracted), not by date.

## Zero-amount payments

- **Observation:** 24 of 14,596 rows in `payment` have `amount = 0`.
- **Evidence:** count of rows where `amount_cents == 0` in the extracted payment table.
- **Impact:** totals are unaffected. Averages per payment are slightly lower than if they were excluded.
- **Decision:** keep them. They are valid rows in the source, and the pipeline should not delete data without a business reason.

## Amount conversion in payment

- **Observation:** `amount` in `payment` is of type `Decimal`.
- **Evidence:** type before conversion is `Decimal`, type after conversion  `int64`.
- **Decision:** `amount` is converted directly from `Decimal` to integer cents. The original column is replaced with the new integer cents column `amount_cents`. **The function assumes there are no nulls in the amount column**.
- **Impact:** integer cents are fast and it will help in avoiding rounding errors.

## Customers with no activity

- **Observation:** all customers have at least one rental and payment activity
- **Evidence:** select count of distinct customer ids in rental and payment tables sakila database all gives 599.
- **Decision:** Used left join to combine customer,rental and payment dataframes on customer id. Added a `fillna(0)`  on `rental_count` and `total_paid_cents` to handle customers with no activity(although there is none).`rental_count` and `total_paid_cents` were converted to integer. A customer with no activity will have `last_rental_date` empty.Test data includes customers with no activity.
- **Impact:** no effect on today's data as all customers have activity but test data successfully implements the decisions.

##  Idempotent load into customer_summary

- **Observation:** running the pipeline [N] times leaves `sakila_analytics.customer_summary` with [599] rows, not [599 * N]
- **Evidence:**
  - row count after run 1: 599, after run 2: 599.
  - after I set one customer's `rental_count` to 0 in `psql` and re-ran the pipeline, the row was corrected.
- **Decision:** `customer_id` is the primary key, and row are written with `INSERT .... ON CONFLICT (customer_id) DO UPDATE`, so an existing customer is updated and not inserted again.The table is created with `CREATE TABLE IF NOW EXISTS`, allowing a safe repeat. Rows are inserted using `exucutemany`, so insertion is done in batches.
- **Impact:** the pipeline can be re-run after failure.

## Reconciliation before loading

- **Observation:** number of customers, number of customer total rentals and sum of total_cents_paid after aggregation and joining matches totals of data extracted from base table.
- **Evidence:** `totals_df["customer_id"].count() != df["customer_id"].count()`,`totals_df["rental_count"].sum() != df["rental_id"].count()`, and `totals_df["total_paid_cents"].sum() != df["total_paid_cents"].sum()` all passed.
- **Decision:** all reconciliation checks are runned together and then raises a `DataQualityError` when any fails listing all failed checks.
- **Impact:** all failed checks are logged together allowing efficient debugging.