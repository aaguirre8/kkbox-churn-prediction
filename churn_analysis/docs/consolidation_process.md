# Data Consolidation Process

This document describes the step-by-step process for consolidating raw data sources into feature datasets ready for churn prediction modeling.

## Overview

The consolidation process transforms multiple raw data sources (members demographics, transaction events, and labels) into user-level feature datasets for training and validation. The process ensures temporal integrity, prevents data leakage, and maintains data quality throughout.

## Step 1: Load Tables

### Data Sources

The process begins by loading five primary data sources:

1. **Members Table** (`members_v3.csv`)
   - User demographic information
   - Contains: member ID (msno), city, birth date (bd), gender, registration method, and registration timestamp
   - Represents a dimension table with slowly changing data (SCD Type 2)

2. **Transactions Table** (`transactions.csv`)
   - User transaction events
   - Contains: member ID, payment details, transaction dates, membership expiration dates, and cancellation flags
   - Represents a fact table with longitudinal/panel data

3. **Transactions V2 Table** (`transactions_v2.csv`)
   - Additional transaction events
   - Same schema as transactions table
   - Originally separated due to data leakage issues in the competition dataset

4. **Train Labels** (`train_labels.csv`)
   - Churn labels for training set users

5. **Train Labels V2** (`train_labels_v2.csv`)
   - Churn labels for validation set users

### Data Type Parsing

After loading, the following transformations are applied:

- **Date Columns**: Converted from integer format (YYYYMMDD) to datetime objects:
  - `registration_init_time`
  - `transaction_date`
  - `membership_expire_date`

- **Categorical Columns**: Converted to string type:
  - `payment_method_id`
  - `is_auto_renew`
  - `city`
  - `gender`
  - `registered_via`

## Step 2: Consolidate Transactional Data

The two transaction files are vertically concatenated to create a single consolidated transaction dataset. This emulates a real-world scenario where all transactional data would be stored in a single table rather than split across multiple files.

**Result**: A unified transaction dataset containing all user transaction events.

## Step 3: Define Prediction Windows

### Temporal Filtering

The consolidated transaction data is split into training and validation sets based on cutoff dates defined in the configuration file. This filtering is critical for preventing temporal data leakage.

**Training Window**: Includes all transactions with dates up to and including the training cutoff date.

**Validation Window**: Includes transactions with dates after the training cutoff date and up to the validation cutoff date.

### Leakage Prevention

The filtering process removes all transactional data beyond each prediction window to prevent the model from "seeing the future." For example:
- If predicting churn in March 2017, only transaction data up to January 31, 2017 is included
- February and March data are excluded to prevent leakage
- This ensures the model only uses information that would have been available at prediction time

## Step 4: Aggregate Transactional Data at User Level

### Aggregation Strategy

Since churn prediction requires user-level features, multiple transaction events per user are aggregated into single user-level records. Transactions are first sorted by date (most recent first) to ensure consistent ordering.

### Aggregation Functions Applied

For each user, the following aggregations are computed:

- **Payment Method ID**: First (most recent) payment method
- **Payment Plan Days**: First value, mean, and sum
- **Plan List Price**: First value, mean, and sum
- **Actual Amount Paid**: First value, mean, and sum
- **Auto Renewal Flag**: First (most recent) value
- **Cancellation Flag**: Sum (total number of cancellations)
- **Transaction Date**: Maximum (most recent transaction date)
- **Membership Expiration Date**: Maximum (latest expiration date)

**Result**: Each user now has a single row with aggregated transaction features, reducing the dataset from millions of transaction records to hundreds of thousands of user records.

## Step 5: Consolidate Transactions with Demographic Data

### Merge Operation

The aggregated transaction datasets (both training and validation) are merged with the members demographic data using a left join on the member ID (`msno`).

**Join Strategy**: Left join ensures all users with transaction data are retained, even if demographic information is missing. This preserves the transactional data integrity while enriching it with available demographic features.

**Data Quality Check**: The merge is validated to ensure no transaction records are lost during the join operation. The row count before and after the merge must be identical.

**Result**: Feature datasets containing both transactional and demographic information for each user.

## Step 6: Add Labels

### Label Integration

Churn labels are added to both training and validation feature datasets using an inner join on member ID.

**Join Strategy**: Inner join ensures only users with both features and labels are included in the final datasets. This is appropriate since labels are required for supervised learning.

**Result**: Complete feature datasets with churn labels, ready for model training and validation.

## Step 7: Data Integrity Validation

Multiple validation checks are performed to ensure data quality and prevent common issues:

### Check 1: Temporal Integrity
- Verifies that no transaction dates exceed their respective cutoff dates
- Ensures no temporal leakage exists in the final datasets
- Raises an error if any violations are detected

### Check 2: Duplicate User Detection
- Confirms that each user appears exactly once per dataset
- Prevents duplicate records that could skew model performance
- Raises an error if duplicates are found

### Check 3: Label Column Validation
- Verifies that the `is_churn` column exists in both datasets
- Reports churn rates for both training and validation sets
- Ensures labels are properly integrated

### Check 4: Membership Expiration Date Distribution
- Examines the range of membership expiration dates
- Helps identify potential data quality issues or outliers
- Provides insight into the temporal span of the data

## Step 8: Save Data

The final consolidated feature datasets are saved as Parquet files:
- Training features dataset
- Validation features dataset

Parquet format is chosen for efficient storage and fast loading, preserving data types and reducing file size compared to CSV format.

## Output Summary

**Training Dataset**:
- User-level features combining transactional aggregations and demographics
- Churn labels included
- All transactions filtered to training window cutoff date

**Validation Dataset**:
- User-level features combining transactional aggregations and demographics
- Churn labels included
- All transactions filtered to validation window cutoff date

Both datasets are ready for feature engineering, model training, and evaluation.