### Agent Knowledge Base - Document 1: The Data Foundation & Temporal Logic

This document describes the raw data, the "secret sauce" of the temporal logic, and the final abstracted feature set used to build the champion model.

### **Part 1: Raw Data Sources & Business Questions**

This is the raw material. Each table is mapped to the business questions it answers.

* **Transactions (`transactions.csv`, `transactions_v2.csv`)**
    * **Product Lens (The "Wallet"):** Answers *how* users pay (`payment_method_id`), *what* plan they buy (`payment_plan_days`), if they pay full price (`plan_list_price` vs `actual_amount_paid`), and most importantly, their *intent* (`is_auto_renew`, `is_cancel`).
    * **Scientist Lens (The "Financial Events"):** A time-series log of all financial interactions, including transaction and expiration dates.

* **User Logs (`user_logs.csv`, `user_logs_v2.csv`)**
    * **Product Lens (The "Behavior"):** Answers *how active* (`total_secs`), *how deep* (`num_100` vs `num_25`), and *how exploratory* (`num_unq`) a user is.
    * **Scientist Lens (The "Behavioral Events"):** A daily aggregate of listening behavior for time-series analysis.

* **Members (`members.csv`, `members_v3.csv`)**
    * **Product Lens (The "Profile"):** Answers *who* (`city`, `bd`, `gender`) and *when* (`registration_init_time` to calculate tenure) they are.
    * **Scientist Lens (The "Demographics"):** A static table of user attributes. The age (`bd`) column has significant outliers.

### **Part 2: The "Secret Sauce" - Core Temporal Logic**

This is the "engine" of the product, based on the KKBox challenge's rolling-window design.

* **The Churn Definition (The "30-Day Grace Period"):**
    * This is the core business rule. `is_churn = 1` (churn) is defined as **"the user did not continue the subscription within 30 days of expiration"**.
    * **The "is_cancel" Trap:** The `is_cancel` field is a *feature*, **not a label**. A user can cancel but still renew within the 30-day window, making them *not* churned.

* **The Rolling Window Simulation:**
    * The product emulates a real-world, sequential, three-month rolling time-window problem.
    * **Window 1 (Training):** Use data *up to Jan 31* to predict Feb expirations (who churn in Mar).
    * **Window 2 (Validation):** Use data *up to Feb 28* to predict Mar expirations (who churn in Apr).
    * **Window 3 (The "Live" Product):** Use data *up to Mar 31* to predict Apr expirations (who churn in May).

* **The "Cardinal Sin" (Temporal Leakage):**
    * The product's logic *must* enforce the `Feature Cutoff Date`.
    * The `cutoff_date` column in the final dataset is the physical key for this split: `2017-01-31` for training and `2017-02-28` for validation.
    * All feature engineering (like binning) was done *only* on a `Train_Only` population to prevent any "peeking" at the validation set's data.

* **Data Assembly (The "Source of Truth"):**
    * The `transactions_v2.csv` file **does not replace** `transactions.csv`.
    * The correct strategy is to concatenate both files: `Full_Transactions = pd.concat([transactions.csv, transactions_v2.csv])`.
    * This is because `transactions_v2.csv` adds new **March** history *and* the old history for *new users*. The product must abstract this two-file system from the user.

* **The "Stale Data" Feature:**
    * The "information horizon" (days between `cutoff_date` and `expiration_date`) is a critical feature.
    * This "staleness" (e.g., data being 1 day old vs. 30 days old) is a real-world variable the model must learn from.

### **Part 3: The Abstraction Layer - Final Feature Set**

This describes the final, model-ready dataset. The engine **abstracts** raw, messy features into clean, engineered insights.

* **Example Abstractions:**
    * `lifetime_tenure_days` -> `tenure_group` (e.g., "1-2yr")
    * `transaction_date_max` -> `recency_group` (e.g., "dormant_60d+")
    * `actual_amount_paid_first` -> `price_tier` (e.g., "standard_99-149")

* **The "Champion" Feature Set (17 Predictors):**
    * This is the story of *why* users churn, based on the final model's inputs.
    * **#1 Driver (Price):** `price_per_day_tier` (68pp churn range).
    * **#2 Driver (Timing):** `expiration_group` (55pp range).
    * **Engagement:** `recency_group` (34pp range).
    * **Intent:** `is_auto_renew_first` (31pp gap) and `payment_method_tier` (33pp range).
    * **Acquisition:** `registration_tier` (35pp range).

---