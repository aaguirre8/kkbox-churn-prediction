# Why is_auto_renew and is_cancel Are Not Data Leakage

The reason neither `is_auto_renew` nor `is_cancel` is a leak is because they are **historical facts about past transactions**, not the definition of the future churn event.

**The churn definition is only one thing:** "did the user fail to make a new transaction in the 30-day window?"

Let's use our Jan 31st cutoff example.

## 1. Why is_auto_renew is Not Leakage

**What it is:** This is a flag on a past transaction. When a user paid on Jan 15th (before your cutoff), they set this flag to 1 or 0.

**What you see on Jan 31st:** You look at that user's last transaction from Jan 15th and observe that `is_auto_renew = 1`. This is a historical fact—a "feature."

**Why it's not the answer:** This flag represents the user's intent on Jan 15th. It is not a guarantee of the future.

* **Scenario A:** The user has `is_auto_renew = 1`. In the "future" (February), their credit card fails. They don't notice. They churn. (Your feature was 1, the label is 1).

* **Scenario B:** The user has `is_auto_renew = 0`. They plan to quit. But in the "future" (February), they see a new album they want and log in to manually re-subscribe. They do not churn. (Your feature was 0, the label is 0).

**Because `is_auto_renew` can be "wrong," it is not leakage.** It's just a very, very powerful feature for your model to learn from.

## 2. Why is_cancel is Not Leakage (This is the "Tricky" One)

This is the most important distinction in the entire dataset.

**The competition explicitly tells us:** "Subscription cancellation does not imply the user has churned."

**What `is_cancel` is:** It is a flag on a past transaction. A user's subscription expires on Feb 15th. On Jan 20th (before your cutoff), they log in and hit the "cancel" button. This creates a transaction row dated Jan 20th with `is_cancel = 1`.

**What you see on Jan 31st:** You look at this user's history and see this "cancellation event" on Jan 20th. This is a historical fact—a "feature."

**What the Churn Label is:** The `is_churn` label is only defined by what happens in the "future" (in the 30-day window after Feb 15th).

**Crucial Scenario:** A user can have `is_cancel = 1` in their past (Jan 20th) but still have `is_churn = 0` in the future.

**How?** The competition data page says: "A user may cancel service subscription... but renew within 30 days."

This user canceled their auto-renewal on Jan 20th, but then (in the "future") manually logged in on Feb 25th and bought a new subscription. Since they renewed within the 30-day window, their final "answer key" label is `is_churn = 0`.

## Summary

* `is_auto_renew` and `is_cancel` are **clues from the past**.
* `is_churn` is the **outcome from the future**.

**Because the clues do not perfectly equal the outcome, they are not leakage**—they are just the most important features you have.