### Agent Knowledge Base - Document 2: The Statistical Insights & Business Narrative

This document outlines the "why" behind the model. It synthesizes the key statistical findings into actionable business narratives.

#### 1. The "Product Manager's" Executive Summary (Top 5 Insights)

1.  **Passive Churn is the *Entire* Problem.** The vast majority of churn (90-95%) is "passive"—users failing to renew, not actively canceling. Therefore, `is_auto_renew` is the most critical feature, with a **37.3 percentage point (pp)** churn gap.
2.  **Long-Term Plans Were a Failed Experiment.** The data proves that long-term (90d+) and high-price (>$180) plans were a "catastrophic failure," resulting in **95-100% churn**. Monthly, low-cost plans are the most "loyal".
3.  **Acquisition Channel *is* LTV.** A user's origin matters more than their demographics. `is_method_7` (mobile app) users have **6x better retention**, and `is_method_41` (credit card) users have **10x better retention**.
4.  **There Are Two "Danger Zones."** The product must flag users in two key windows: the **"New User Spike" (0-1 month)**, where churn is 55%, and the **"Disengagement Zone" (31-60 days of inactivity)**, where churn spikes to 72%.
5.  **Binning Was the "Aha!" Moment.** The initial analysis using linear correlation was **"completely wrong"**. Binning continuous features was the key that unlocked the *true* insights, revealing `Price Per Day` (68 pp range) and `Days to Expiration` (55 pp range) as the two strongest predictors in the entire dataset.

#### 2. The Core Churn Narrative: Passive vs. Active Churn

The product's story is *not* about users actively hating the service; it's about friction and forgetfulness.

* **Passive Churn (The Main Villain):**
    * This accounts for **90-95% of all churn**.
    * The signal is `is_auto_renew`. Users with it OFF churn at **6.1x the rate** of users with it ON.
    * **The "Ticking Time Bomb":** Long-tenure "survivor" users have a 93% auto-renew adoption. New users have only a **43-44% adoption rate**. This is a massive future churn liability.

* **Active Churn (The Rare Nuisance):**
    * This accounts for only **5-10% of churn**.
    * The signal is `cancel_group`. It's rare (75% of users have 0 cancels) but clear: each cancelation adds risk, with 2+ cancels leading to **62.24% churn**.

#### 3. The "Failed Promotions" - A Catastrophic Business Experiment

The data tells a clear story of a failed promotional campaign that attracted "deal-seekers," not loyal users.

* **The "Symptoms" of the Failure:**
    * **Plan Length:** Monthly plans (39.58% churn) are the *most* loyal. All other plans (quarterly, annual) have catastrophic churn (60-100%).
    * **Price Per Day:** This is the **#1 strongest feature (68 pp range)**. "Value" plans (<$4/day) are loyal (7.36% churn); "Premium" plans are not.
    * **Payment Method:** `is_method_32` was a promotional payment method that resulted in **100% churn**.
    * **Temporal Marker:** The `expiration_group` feature's "90d+" bin (96-100% churn) is the statistical marker for this exact failed cohort.
* **The Product's Conclusion:** The engine knows to flag long-term, high-priced plans as *high-risk*, which is the opposite of traditional business logic.

#### 4. The Acquisition & LTV Story: A Tale of Two Onboardings

A user's LTV is effectively set the moment they sign up.

* **The "Golden Path" (High LTV):**
    * **Channel:** `is_method_7` (Mobile App Signup). This is the strongest demographic feature (V=0.303). It has a **26.22 pp lower churn rate** and **6x better retention**.
    * **Payment:** `is_method_41` (Credit Card). This has a **29.17 pp lower churn rate** and **10x better retention**.
    * **The Strategy:** The product's insight is to drive users to a **"mobile-first"** flow that pushes for credit card signups.

* **The "Broken Path" (Low LTV):**
    * **Channel:** `registration_tier` 2 & 3 (Web/Partner signups like Methods 3, 4, 9).
    * **Payment:** `is_method_38` (Manual/High-Friction like convenience stores). This group has a **43-58% churn rate**.
    * **The Opportunity:** The product can identify the #1 retention opportunity: **"convert Method 38 users to Method 41"**.

#### 5. The "Danger Zones" - Key Moments for Intervention

The model's temporal features tell the PM *when* to act.

1.  **The "New User Spike":** `tenure_group` (0-1 month) shows the highest risk, with **54.87% churn**. This is the critical onboarding window.
2.  **The "Disengagement Zone":** `recency_group` (31-60 days inactive) is the "decision window" where churn spikes to **71.79%**.
3.  **The "Fatigue Uptick":** `tenure_group` (2-3 years) shows churn rising again as loyal users get fatigued.
* **The Product's Action:** The engine must flag users *before* they enter these windows (e.g., at 30 days of inactivity, not 60).

#### 6. The "Survivorship Bias" Insight (When Missing Data is Good)

This is a key statistical insight the engine must understand to avoid "sign reversal" errors.

* **The Insight:** `age_missing`, `gender_missing`, `city_missing`, and "legacy" payment methods (like 34) all show *extremely low churn*.
* **The "Why":** This is *not* because missing data is good. It's because these users are **"long-tenure, loyal survivors"** who signed up when demographic collection was optional.
* **The Trap:** `gender` (Male vs. Female) has **zero predictive value**. The *only* signal in that feature is the "missingness".
* **The Product's Logic:** The model must know that "missing age/gender" is a *positive loyalty signal* for an existing user, not a data quality problem.

---