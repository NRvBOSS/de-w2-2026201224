# Data Cleaning Decisions

**Student ID:** 2026201224

This document explains the main decisions made during the cleaning and merging process.

## 1. Duplicate order IDs

**Problem:** The orders dataset contained duplicate order IDs.

**Decision:** Keep the first record for each `order_id` and remove subsequent duplicates.

**Alternative considered:** Keep all records.

**Reason:** An order ID is expected to identify one order. Keeping duplicate IDs could inflate revenue and order counts.

## 2. Missing order amounts

**Problem:** Some orders had missing `amount` values.

**Decision:** Remove records with missing amounts.

**Alternative considered:** Replace missing amounts with the mean or median.

**Reason:** Revenue calculations require a known amount. Imputation would introduce estimated financial values that were not present in the source data.

## 3. Negative order amounts

**Problem:** The dataset contained negative amounts.

**Decision:** Remove records with negative amounts.

**Alternative considered:** Convert negative values to positive using absolute values.

**Reason:** Automatically changing the sign could incorrectly turn invalid records into revenue. There was no confirmed evidence that negative values represented legitimate refunds.

## 4. Future-dated orders

**Problem:** Some records had dates later than the accepted project period.

**Decision:** Remove orders dated after 2026-12-31.

**Alternative considered:** Keep all dates.

**Reason:** The dataset's analysis period ends in 2026. Future-dated records could distort monthly analysis.

## 5. City name normalization

**Problem:** City names appeared in different spellings and capitalization, for example `Baku`, `baki`, `Bakı`, `Ganja`, `Gəncə` and `GANJA`.

**Decision:** Normalize known variants into four standard city names: Bakı, Gəncə, Lənkəran and Sumqayıt.

**Alternative considered:** Keep the original values.

**Reason:** Different spellings of the same city would otherwise appear as separate groups in analytical results.

## 6. Customer deduplication

**Problem:** The customer dataset contained duplicate customer IDs.

**Decision:** Keep the most complete record for each customer ID.

**Alternative considered:** Keep every record or arbitrarily keep the last record.

**Reason:** Customer IDs should be unique, and retaining the most complete available record preserves more useful customer information.

## 7. IQR outliers

**Problem:** The amount column contained high values outside the IQR upper boundary.

**Decision:** Flag high outliers using an `is_outlier` column but retain the records.

**Alternative considered:** Delete every value above the IQR upper boundary.

**Reason:** High order amounts may represent legitimate large purchases. There was insufficient evidence to classify all such values as errors. Removing them could distort revenue analysis.

## 8. Unmatched orders

**Problem:** After cleaning, 828 orders did not have a matching customer record. These orders belonged to 30 distinct customer IDs.

**Decision:** Save unmatched records separately in `data/unmatched_orders.csv` and use matched records for customer-based analysis.

**Alternative considered:** Delete unmatched records without preserving them or include them in the matched dataset.

**Reason:** Keeping them separately preserves potentially useful data while preventing incomplete customer information from contaminating the merged dataset.

## 9. Missing customer attributes

**Problem:** Some customer attributes, including email, were missing.

**Decision:** Do not invent missing email or contact information.

**Alternative considered:** Fill missing values with fabricated addresses or arbitrary defaults.

**Reason:** Fabricated contact information would reduce data accuracy. Missing values should remain identifiable unless a trustworthy source provides the correct information.

## 10. Merge validation

**Decision:** Merge using `customer_id`, `validate="many_to_one"` and `indicator=True`.

**Reason:** Multiple orders may belong to one customer, but each customer ID must identify at most one row in the cleaned customer table. Merge validation helps detect violations of this relationship.
