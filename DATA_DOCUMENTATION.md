### Tables

#### train.csv
The train set, containing the user ids and whether they have churned.

* **msno**: user id
* **is_churn**: This is the target variable. Churn is defined as whether the user did not continue the subscription within 30 days of expiration. is_churn = 1 means churn, is_churn = 0 means renewal.

#### train_v2.csv
Same format as train.csv, refreshed 11/06/2017, contains the churn data for March, 2017.

#### sample_submission_zero.csv
The test set, containing the user ids, in the format that we expect you to submit.

* **msno**: user id
* **is_churn**: This is what you will predict. Churn is defined as whether the user did not continue the subscription within 30 days of expiration. is_churn = 1 means churn, is_churn = 0 means renewal.

#### sample_submission_v2.csv
Same format as sample_submission_zero.csv, refreshed 11/06/2017, contains the test data for April, 2017.

#### transactions.csv
Transactions of users up until 2/28/2017.

* **msno**: user id
* **payment_method_id**: payment method
* **payment_plan_days**: length of membership plan in days
* **plan_list_price**: in New Taiwan Dollar (NTD)
* **actual_amount_paid**: in New Taiwan Dollar (NTD)
* **is_auto_renew**: whether the subscription auto-renews
* **transaction_date**: format %Y%m%d
* **membership_expire_date**: format %Y%m%d
* **is_cancel**: whether or not the user canceled the membership in this transaction

#### transactions_v2.csv
Same format as transactions.csv, refreshed 11/06/2017, contains the transactions data until 3/31/2017.

#### user_logs.csv
Daily user logs describing listening behaviors of a user. Data collected until 2/28/2017.

* **msno**: user id
* **date**: format %Y%m%d
* **num_25**: # of songs played less than 25% of the song length
* **num_50**: # of songs played between 25% to 50% of the song length
* **num_75**: # of songs played between 50% to 75% of the song length
* **num_985**: # of songs played between 75% to 98.5% of the song length
* **num_100**: # of songs played over 98.5% of the song length
* **num_unq**: # of unique songs played
* **total_secs**: total seconds played

#### user_logs_v2.csv
Same format as user_logs.csv, refreshed 11/06/2017, contains the user logs data until 3/31/2017.

#### members.csv
User information. Note that not every user in the dataset is available.

* **msno**: user id
* **city**: city code
* **bd**: age. Note: this column has outlier values ranging from -7000 to 2015, please use your judgement.
* **gender**: gender of the user
* **registered_via**: registration method
* **registration_init_time**: format %Y%m%d
* **expiration_date**: format %Y%m%d, taken as a snapshot at which the member.csv is extracted. Not representing the actual churn behavior.

#### members_v3.csv
Refreshed 11/13/2017, replaces members.csv data with the expiration date data removed.

---

### Data Extraction Details

We include the code "WSDMChurnLabeller.scala" for generating labels for the user of our interest. The code provided is the one we used to generate the label for the test data set. Note that the date values in the script is modified so it is easier to run on personal laptops. On our cluster, the log history starts from 2015-01-01 to 2017-03-31. With the provision of the user label generator, we encourage participants to generate training labels using data not included in our sample training labels.

One important information in the data extraction process is the definition of membership expiration date. Suppose we have a sequence for a user with the tuple of (transaction date, membership expiration date, and is_cancel):