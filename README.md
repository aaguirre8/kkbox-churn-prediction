# kkbox-churn-prediction

This repo presents an end-to-end workflow for building a customer churn prediction model.

## What is the problem?
Predicts whether a user will churn after their subscription expires.

## Business Impact
**From Prediction to Strategic Decision-Making:** The objective is not merely to classify users as `churn` or `no-churn`, but to create a robust, leakage-safe forecasting tool that provides actionable business intelligence. The core value delivered is twofold:

1. **A calibrated forecast** of the monthly churn rate and the expected number of churning users.

2. **A strategic simulation engine** that allows stakeholders to test the ROI of potential retention campaigns by quantifying their impact on the churn rate.

## Problem Statement
Currently, the company uses survival analysis techniques to determine the residual membership life time for each subscriber. By adopting different methods, KKBOX anticipates they’ll discover new insights to why users leave so they can be proactive in keeping users dancing.