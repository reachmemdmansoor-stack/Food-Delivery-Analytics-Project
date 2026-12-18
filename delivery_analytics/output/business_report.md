# Online food delivery business analysis

## Executive summary

The dataset contains 100,000 orders, including 15,036 cancellations (15.04%). Recorded or reconstructed delivered revenue is 93,648,588.00 in source currency units. Amount coverage is 54.75% of delivered orders. Average known order value after discount is 2,013.21.

Average recorded delivery time is 127.5 minutes. Average delivery rating is 2.99/5. Estimated profit is 14,047,519.17, with a revenue-weighted margin of 15.00% on the same known-amount subset.

## Monthly revenue

| month | known_orders | revenue | estimated_profit |
| --- | --- | --- | --- |
| 2024-01 | 3949 | 7,932,647.00 | 1,155,122.92 |
| 2024-02 | 3680 | 7,341,164.00 | 1,121,757.63 |
| 2024-03 | 3863 | 7,694,504.00 | 1,152,324.91 |
| 2024-04 | 3806 | 7,563,657.00 | 1,172,307.64 |
| 2024-05 | 3860 | 7,940,724.00 | 1,150,584.53 |
| 2024-06 | 3762 | 7,741,003.00 | 1,216,538.10 |
| 2024-07 | 4003 | 8,170,429.00 | 1,209,278.56 |
| 2024-08 | 3884 | 7,820,185.00 | 1,167,018.80 |
| 2024-09 | 3872 | 7,816,787.00 | 1,204,037.17 |
| 2024-10 | 3820 | 7,552,030.00 | 1,115,584.90 |
| 2024-11 | 3802 | 7,556,161.00 | 1,093,955.89 |
| 2024-12 | 3747 | 7,588,355.00 | 1,143,657.70 |
| Unknown | 469 | 930,942.00 | 145,350.42 |

## Revenue by city

| city | known_orders | revenue | estimated_profit |
| --- | --- | --- | --- |
| Bangalore | 7864 | 15,908,877.00 | 2,397,458.18 |
| Unknown | 7847 | 15,800,009.00 | 2,405,026.25 |
| Hyderabad | 7786 | 15,585,290.00 | 2,379,851.48 |
| Chennai | 7681 | 15,573,009.00 | 2,285,867.46 |
| Delhi | 7672 | 15,396,862.00 | 2,285,697.77 |
| Mumbai | 7667 | 15,384,541.00 | 2,293,618.03 |

## Revenue by cuisine

| cuisine | known_orders | revenue | estimated_profit |
| --- | --- | --- | --- |
| Unknown | 7872 | 16,036,928.00 | 2,442,581.58 |
| Mexican | 7825 | 15,901,285.00 | 2,432,176.93 |
| Indian | 7766 | 15,626,211.00 | 2,309,165.05 |
| Chinese | 7773 | 15,574,786.00 | 2,317,342.01 |
| Arabian | 7747 | 15,462,836.00 | 2,282,687.70 |
| Italian | 7534 | 15,046,542.00 | 2,263,565.90 |

## Delivery distance and time

| distance_band | orders | mean_minutes | mean_rating |
| --- | --- | --- | --- |
| (-0.001, 2.0] | 3157 | 129.32 | 2.96 |
| (10.0, 20.0] | 5675 | 128.50 | 3.00 |
| (2.0, 5.0] | 9498 | 125.20 | 3.01 |
| (20.0, 100.0] | 22538 | 128.32 | 2.99 |
| (5.0, 10.0] | 15744 | 126.99 | 2.98 |
| Unknown | 28352 | 127.40 | 3.00 |

Distance and delivery time have a Pearson correlation of 0.007 among delivered orders with both observations.

### Delivery time and rating

| delivery_category | observations | mean_rating | mean_minutes |
| --- | --- | --- | --- |
| Fast | 4610 | 3.01 | 24.52 |
| Moderate | 13762 | 2.99 | 44.42 |
| Slow | 28829 | 2.99 | 183.88 |
| Unknown | 23715 | 2.99 | Unknown |

## Discounts and estimated profit

| discount_band | orders | mean_estimated_profit | mean_margin_ratio |
| --- | --- | --- | --- |
| 10–under 20% | 5127 | 161.86 | 0.15 |
| 20% or more | 6775 | 56.68 | 0.15 |
| None | 9582 | 306.14 | 0.15 |
| Under 10% | 25690 | 386.82 | 0.15 |
| Unknown | 37790 | Unknown | 0.15 |

## Cancellation reasons

| reason | orders |
| --- | --- |
| Unknown | 6005 |
| Late Delivery | 3059 |
| Customer Cancelled | 2993 |
| Restaurant Issue | 2979 |

## Highest restaurant cancellation rates

Minimum 50 orders per source restaurant ID. Source IDs have conflicting names and cuisines, so investigate identity before taking action.

| restaurant_id | orders | cancelled | cancel_rate |
| --- | --- | --- | --- |
| RES871 | 102 | 26 | 0.25 |
| RES481 | 102 | 25 | 0.25 |
| RES497 | 92 | 22 | 0.24 |
| RES344 | 114 | 27 | 0.24 |
| RES874 | 106 | 25 | 0.24 |
| RES921 | 111 | 26 | 0.23 |
| RES117 | 129 | 30 | 0.23 |
| RES455 | 112 | 26 | 0.23 |
| RES607 | 100 | 23 | 0.23 |
| RES384 | 122 | 28 | 0.23 |

## Highest restaurant ratings

Minimum 50 valid delivered ratings per source restaurant ID.

| restaurant_id | ratings | mean_rating |
| --- | --- | --- |
| RES133 | 73 | 4.23 |
| RES213 | 87 | 4.22 |
| RES869 | 60 | 4.22 |
| RES344 | 67 | 4.21 |
| RES371 | 81 | 4.20 |
| RES425 | 81 | 4.20 |
| RES282 | 82 | 4.20 |
| RES658 | 81 | 4.19 |
| RES639 | 59 | 4.18 |
| RES970 | 79 | 4.18 |

## Customer and demand patterns

### Age groups

| age_group | known_orders | revenue | estimated_profit |
| --- | --- | --- | --- |
| 18–24 | 3798 | 7,595,996.00 | 1,121,723.61 |
| 25–34 | 5498 | 11,145,065.00 | 1,716,134.10 |
| 35–44 | 5420 | 10,707,745.00 | 1,547,024.64 |
| 45–54 | 5408 | 11,034,210.00 | 1,607,090.46 |
| 55–100 | 3248 | 6,448,256.00 | 967,699.32 |
| Unknown | 23145 | 46,717,316.00 | 7,087,847.04 |

### Top customers by known spend

| customer_id | count | sum |
| --- | --- | --- |
| CUST5267 | 15 | 42,513.00 |
| CUST6706 | 12 | 36,765.00 |
| CUST8524 | 12 | 36,163.00 |
| CUST1258 | 12 | 35,619.00 |
| CUST5409 | 10 | 35,285.00 |
| CUST3471 | 12 | 33,424.00 |
| CUST7990 | 13 | 32,604.00 |
| CUST8132 | 10 | 32,519.00 |
| CUST5219 | 13 | 32,419.00 |
| CUST7591 | 12 | 31,996.00 |

### Day type

| day_type | orders | cancelled | cancel_rate |
| --- | --- | --- | --- |
| Weekday | 70618 | 10627 | 0.15 |
| Weekend | 28368 | 4259 | 0.15 |
| Unknown | 1014 | 150 | 0.15 |

### Peak flag

| peak_hour | orders | cancelled | cancel_rate |
| --- | --- | --- | --- |
| 0.00 | 33585 | 5021 | 0.15 |
| 1.00 | 33453 | 5083 | 0.15 |
| Unknown | 32962 | 4932 | 0.15 |

### Payment mode

| payment_mode | orders | cancelled | cancel_rate |
| --- | --- | --- | --- |
| COD | 19977 | 3013 | 0.15 |
| Card | 20094 | 3003 | 0.15 |
| UPI | 19932 | 2990 | 0.15 |
| Wallet | 20086 | 3005 | 0.15 |
| Unknown | 19911 | 3025 | 0.15 |

## Delivered amount coverage by city

| city | delivered | known_amounts | coverage_pct |
| --- | --- | --- | --- |
| Bangalore | 14231 | 7864 | 55.26 |
| Chennai | 13988 | 7681 | 54.91 |
| Delhi | 14181 | 7672 | 54.10 |
| Hyderabad | 14326 | 7786 | 54.35 |
| Mumbai | 14032 | 7667 | 54.64 |
| Unknown | 14206 | 7847 | 55.24 |

## Decisions and limitations

Start a cancellation review in the highest-rate restaurant IDs shown above. Validate identity and reason capture first. The largest recorded city revenue group is Bangalore. Compare amount coverage by city before allocating marketing spend. Use the distance table to test dispatch changes with a controlled pilot. Discount comparisons are descriptive and cannot establish causal impact. Missing values may be nonrandom. Revenue excludes cancelled orders and unknown amounts. Profit is estimated as final amount times the supplied margin ratio. No usable order hour is available, so peak analysis uses the supplied flag.
