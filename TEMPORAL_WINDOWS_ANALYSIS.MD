# A Definitive Analysis of the KKBox Churn Prediction Dataset: Deconstructing the Sequential Temporal Windows

## The Temporal Structure of the KKBox Churn Dataset

This report provides an exhaustive deconstruction of the WSDM - KKBox Churn Prediction Challenge dataset, submitted in response to a technical query regarding its temporal structure.

The central query—whether the dataset was "artificially" constructed to only include users whose memberships expire in April to predict May—is **factually correct for the final test set** but represents an oversimplification of the dataset in its entirety.

The KKBox dataset is not a single, static snapshot. It is a **sequential, three-month rolling time-window dataset**. This structure, which mimics a real-world, out-of-time prediction task, was the result of a mid-competition data refresh. This refresh effectively created three distinct prediction problems:

1. Window 1 (train.csv): Predict churn in March 2017 for users whose subscriptions expired in February 2017.   

2. Window 2 (train_v2.csv): Predict churn in April 2017 for users whose subscriptions expired in March 2017.   

3. Window 3 (Final Test Set): Predict churn in May 2017 for users whose subscriptions expire in April 2017.   

The transactions_v2.csv file, which is a source of confusion, is a **supplemental file**, not a replacement. It was introduced to "bridge" the temporal gap created by the new test set (Window 3). It contains two essential components: (1) all user transactions for the new month of history, **March 2017**, and (2) the entire historical backlog for "new users" who appeared in the April test set but were not present in the original data. 

This report will first establish the definitive timeline of these three prediction windows. It will then analyze the mid-competition data refresh that created this structure, validate the "April-to-May" hypothesis, and provide a technical deconstruction of the transactions_v2 table. Finally, it will provide a prescriptive algorithm for label reconstruction and detail the critical implications for valid model development.

## Section 1. The KKBox Prediction Challenge: A Timeline of Sequential Monthly Windows
The dataset's foundational structure is a series of three sequential, one-month-apart prediction tasks. This structure is not arbitrary; it mimics a real-world business scenario: using the historical performance of churn models from February and March to build a new model that predicts churn for April.

**Window 1: train.csv (The Original Training Set)**

* **Population:** This file consists of a set of users (msno) whose subscriptions were set to expire in February 2017.   

* **Target Label (is_churn):** The label defines the user's churn status "roughly in the month of March 2017". The official churn definition is a failure to renew "within 30 days of expiration". For a user expiring on February 10, 2017, this 30-day window would end on March 12, 2017.   

* **Feature Cutoff Date:** To correctly train a model on this data without temporal leakage, all features (e.g., "days since last login," "total transactions") must be calculated using only data available up to January 31, 2017.

**Window 2: train_v2.csv (The Former Test Set)**

* **Origin:** This file is the original test set for the competition. Due to a data "leakage" issue, the competition admins released the "solution of those" (the is_churn labels) and repurposed this file as additional training data.   

* **Population:** This file consists of users whose subscriptions were set to expire in March 2017.   

* **Target Label (is_churn):** The label defines the user's churn status "roughly in the month of April 2017".   

* **Feature Cutoff Date:** To use this file for validation or training, all features must be calculated using data available up to February 28, 2017.

**Window 3: sample_submission_v2.csv (The Final Test Set)**

* **Origin:** This is the "refreshed test data" created after the leakage incident invalidated the original test set.

* **Population:** This file consists of users whose subscriptions are set to expire in April 2017.

* **Target Label (is_churn):** This is the un-labeled target variable that competitors must predict. Following the 30-day rule, the label represents the churn status "roughly in the month of May 2017".

* **Feature Cutoff Date:** The historical data provided for feature engineering (transactions and user logs) ends on March 31, 2017.

**The Master Timeline of the KKBox Churn Dataset**

The naming convention of the files is a primary source of confusion; train_v2.csv is not a "version 2" of train.csv. It is the next sequential month of data. The competition provides (Feb -> Mar) data, then (Mar -> Apr) data, to build a model that predicts (Apr -> May). This structure is an explicit, out-of-time validation framework.

The relationship between the files and their corresponding time windows is summarized below.

| File Name | File Purpose | Target User Population | Churn Window (Target) | Feature Engineering Cutoff Date |
|-----------|--------------|-------------------------|----------------------|----------------------------------|
| train.csv | Initial Training Set | Users with subscription expiring in Feb 2017 | Renewal behavior 30 days post-expiration (i.e., March 2017) | Jan 31, 2017 |
| train_v2.csv | Secondary Training Set (Old Test Set) | Users with subscription expiring in March 2017 | Renewal behavior 30 days post-expiration (i.e., April 2017) | Feb 28, 2017 |
| sample_submission_v2.csv | Final Test Set | Users with subscription expiring in April 2017 | Renewal behavior 30 days post-expiration (i.e., May 2017) | Mar 31, 2017 |

**Deconstructing the Leak**

The nature of the leak can be inferred from a specific, subtle clue in the admin announcement: "We have removed the previous expiration date column [from the members file] since it caused controversy".

This statement is the key to understanding the leak. The members.csv file was a static snapshot of user metadata. The "controversy" implies that this static file contained data "from the future."

A plausible scenario for the leak is as follows:

1. The original test set (test.csv, now train_v2.csv) was for users expiring in March 2017, with the goal of predicting churn in April 2017.

2. A static user metadata file (members.csv) was provided, which was likely generated after the April churn window (e.g., in May 2017).

3. A competitor could look up a user msno from the March test set in this members.csv file.

4. If that file's expiration_date column showed a date in May 2017 (or later), it proved that the user had successfully renewed their subscription in April.

5. This "leaked" the correct answer (is_churn = 0) for a subset of the test data, invalidating the competition.

**The Ripple Effect: Creation of the _v2 Files**

The administrators' solution was to invalidate the entire (Mar -> Apr) prediction task and shift the competition forward by one month. This single decision forced the creation of the entire _v2 file set:

* **train_v2.csv:** The old, leaked test set, now with the "solution" (the is_churn labels) provided, to be used as new training data.

* **sample_submission_v2.csv:** The new, un-leaked test set, containing users for the (Apr -> May) prediction window.

* **transactions_v2.csv / user_logs_v2.csv:** New data files containing the history from March 2017. This new history was required so that competitors could build features for the new April test set.

* **members_v2.csv / members_v3.csv:** The "patched" user metadata files, which crucially removed the controversial expiration_date column that caused the original leak.

## Section 3. Deconstruction of the User's Hypothesis: Predicting May from April

The query asks whether the dataset "artificially have included ONLY users whose membership expires in April, to predict may." This hypothesis is correct in its assessment of the final test set but must be scoped properly.

### Analysis Part 1: "users whose membership expires in April"

This part of the hypothesis is correct and explicitly confirmed by competition data and participant analysis.

* The competition's "UPDATE" text states: "we have refreshed the test data to predict user churn in the month of April, 2017".

* A paper from a winning team confirms: "The setting of the challenge is to... perform churn prediction for April".

* A competitor's analysis on the official discussion forum corroborates this: "If you look at the submission msno's, almost all of the membership expiration dates are in April 2017".

Therefore, the target population for the final prediction task (`sample_submission_v2.csv`) is, by design, the cohort of users whose subscriptions are due to expire in April 2017.

### Analysis Part 2: "to predict may"

This part of the hypothesis is a correct logical deduction based on the official, and "tricky," churn definition.

**The Churn Definition:** "Churn is defined as whether the user did not continue the subscription within 30 days of expiration".

**Logical Application:**

1. Consider a user in the final test set.

2. This user's subscription expires on a date in April, for example, April 15, 2017.

3. The 30-day "grace period" for renewal begins the next day and ends 30 days after expiration, on May 15, 2017.

4. If the user's next valid subscription transaction occurs after May 15, 2017 (or not at all), their true label is `is_churn = 1`.

5. If their next transaction occurs before May 15, 2017, their true label is `is_churn = 0`.

Thus, the "churn event" (or "non-churn event") is an action (or inaction) that is measured almost entirely within the month of May 2017.

**The hypothesis is therefore validated.** The final task is: "Using all historical data available up to March 31, 2017, predict which users (whose subscriptions expire in April) will fail to renew in May."

### Falsification of the "ONLY" Clause

The only part of the hypothesis that is an oversimplification is the word "ONLY." While the final test set is for April expirations, the training files are not.

* `train.csv` contains users expiring in February 2017.

* `train_v2.csv` contains users expiring in March 2017.

The entire dataset is not "ONLY" April expirations; it is a sequential collection of Feb, Mar, and Apr expirations, with the corresponding churn labels for Mar, Apr, and May, respectively.

## Section 4. The Transaction Tables: A Definitive Guide to transactions.csv and transactions_v2.csv

A precise understanding of the transaction tables is required to correctly build features for any of the three time windows.

### transactions.csv (The Original History File)

**Data Content:** This file contains all user transactions up to and including February 28, 2017.

**Primary Purpose:** This file provides the complete historical data necessary to build features for the first two prediction windows: train.csv (Feb expirations) and train_v2.csv (Mar expirations).

### transactions_v2.csv (The Supplemental File)

**Crucial Distinction:** This file augments, but does not replace, transactions.csv. Both files are required for a complete analysis.

**Data Content:** The admin post explicitly details its two-part contents:

* **"new (March) transactions":** This is the next "block" of time. It provides the transaction history for all users from March 1, 2017, to March 31, 2017. This data is the primary source for feature engineering for the final test set (sample_submission_v2.csv).

* **"extra historical transactions... dates before 3/1/2017":** This is a critical and subtle component. The new test set (Apr expirations) contained "some new users... previously unseen". These users had no history in the original transactions.csv. To allow modeling for them, the admins included their entire historical backlog (e.g., from 2015, 2016) in transactions_v2.csv.

### The Correct Aggregation Strategy

The data structure implies a specific, correct method for data aggregation.

* A fatal error would be to use only transactions_v2.csv to build features for the final test set. This would ignore the entire pre-March 2017 history for all original users.

* The correct strategy is to concatenate the two files: `Full_Transactions = pd.concat([transactions.csv, transactions_v2.csv])`. This combined dataframe (of approximately 21.5 million + 1.05 million records) is the true "source of truth" for all transaction history.

**Summary:** The transaction tables are split by both time and user population. transactions.csv contains history for the original user base up to Feb 28, while transactions_v2.csv contains March history for all users plus pre-March history for new users. Concatenation is the only method to correctly assemble the complete timeline.

## Section 5. A Prescriptive Guide: Reconstructing the is_churn Label from Transaction History

The churn labels in train.csv and train_v2.csv are the ground truth. However, as noted by several competition participants, regenerating these labels from the raw transaction data is a valuable exercise to ensure a deep understanding of the problem. This process can be reverse-engineered from the churn definition.

The following algorithm outlines the logic:

### Step 1: Load and Combine Data

* Load transactions.csv and transactions_v2.csv.
* Combine them into a single dataframe: `df_trans_full = pd.concat([df_trans_1, df_trans_2])`.
* Ensure all `transaction_date` and `membership_expire_date` columns are converted to datetime objects.

### Step 2: Define Target Window

* To re-create the train_v2.csv labels, set `Target_Month_Start = '2017-03-01'` and `Target_Month_End = '2017-03-31'`.

### Step 3: Identify Target Population

* Filter `df_trans_full` to find all transactions where `membership_expire_date` falls within the target month.
* Extract the set of unique `msno` identifiers from this filtered set. This is the user population for train_v2.csv.

### Step 4: Determine Churn Status (Iterative Logic)

For each `msno` in the target population:

1. Isolate all transactions for that user and sort them by `transaction_date`.
2. Find all of the user's transactions that expire within the target month (e.g., March 2017).
3. From this subset, find the latest (maximum) `membership_expire_date`. This is the `Last_Expiry_Date`.
4. Define the 30-day grace period: `Churn_Window_End = Last_Expiry_Date + 30 days`.
5. Search for any new transactions from this user where the `transaction_date` is after `Last_Expiry_Date` but on or before `Churn_Window_End`.
6. If no such renewal transaction exists, the user is labeled `is_churn = 1`.
7. If any valid renewal transaction exists in this window, the user is labeled `is_churn = 0`.

### Step 5: Return Labels

This process will generate a set of `msno` and `is_churn` labels that match the train_v2.csv file. The same logic, applied to `Target_Month = '2017-02'`, re-creates train.csv.

### Critical Nuance: The is_cancel Field

A critical nuance in this process is the `is_cancel` field. The competition data description explicitly warns: "Subscription cancellation does not imply the user has churned. A user may cancel... but renew within 30 days". The algorithm above correctly handles this. The `is_cancel` field is a feature for modeling, but it is irrelevant for label generation. The only criterion for churn is the absence of a new transaction in the grace period.

## Section 6. Concluding Analysis: Implications for Model Validation and Feature Engineering

The complex, rolling-window structure of the KKBox dataset has profound implications for model development.

### The Cardinal Sin: Temporal Leakage

Any model that does not respect the three distinct temporal cutoffs (Jan 31, Feb 28, Mar 31) is invalid.

**Example of Error:** A researcher might concatenate train.csv and train_v2.csv and then generate features for this combined set using a single cutoff date of Mar 31. This model would be "peeking into the future" for the train.csv (Feb) users, as it would use data from Feb and Mar to predict a Feb churn event. This will result in radically inflated validation scores that do not generalize to the out-of-time test set.

### The "Information Horizon" Problem

The cutoff date for the final test set is March 31, 2017. The test set itself contains users expiring throughout April.

* For a user expiring on April 1st, the features (calculated as of Mar 31) are only 1 day old, or "fresh."
* For a user expiring on April 30th, the features are 30 days old, or "stale."

This delta—the number of days between the feature cutoff date and the subscription expiration date—is itself a critical meta-feature. The model must learn to make predictions using data of varying staleness.

### Recommended Validation Framework

A robust model must be validated using the same temporal structure as the competition.

#### Validation Phase:

* **Training Set:** train.csv (Feb expirations).
  * **Feature Engineering:** Generate features for this set using Full_Transactions with a hard cutoff date of Jan 31, 2017.

* **Validation Set:** train_v2.csv (Mar expirations).
  * **Feature Engineering:** Generate features for this set using Full_Transactions with a hard cutoff date of Feb 28, 2017.

A model trained on the (Feb @ Jan 31) data and evaluated on the (Mar @ Feb 28) data provides a realistic, out-of-time performance metric.

#### Submission Phase:

* **Full Training Data:** Concatenate the two training sets, each with its features generated at its own respective cutoff date.

* **Test Set:** sample_submission_v2.csv (Apr expirations).
  * **Feature Engineering:** Generate features for this set using Full_Transactions with a hard cutoff date of Mar 31, 2017.

Train the final model on the full, time-aware training data and predict on the test set.

### Conclusion

In conclusion, the KKBox churn dataset, while confusingly structured due to a mid-competition refresh, is a high-quality, real-world benchmark for time-series churn prediction. Its complexity is a feature, not a bug, as it forces researchers to correctly handle temporal cutoffs, data-refresh cycles, and rolling-window validation. The hypothesis that the final task is to predict May churn from April expirations is not only correct but is the key to unlocking the (Apr→May) prediction problem that defines the competition's ultimate challenge.

