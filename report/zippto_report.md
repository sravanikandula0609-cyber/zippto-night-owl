# Zippto Night Owl: Are late-night orders making or losing money?

**By:** Kandula Sravani  
**Track:** Data Analyst (Gen AI) - Build  
**Dashboard:** https://zippto-night-owl-sravani.streamlit.app/  
**GitHub:** https://github.com/sravanikandula0609-cyber/zippto-night-owl

## My main answer

Customers are using night delivery, but it is losing money today.

After cleaning the data, I found that night orders lose **Rs 24.36 per order** after including the fixed cost of keeping stores open at night. Day orders earn **Rs 94.88 per order**.

So my recommendation is: **do not expand night delivery now. First reduce the night cost or increase night order volume.**

## One-page CFO memo

**Subject:** Should Zippto continue midnight to 4 AM delivery?

Sir/Madam,

I checked the Zippto order data after cleaning duplicates, test orders, city spelling mistakes and UTC/IST time problems. I got **316,981 delivered orders** in the full cleaned data.

Since the night launch on 28 September 2026, there were **173,726 delivered orders**. Night orders were **29,343**, which is **16.89%** of the total.

Night customers order smaller baskets. Night AOV was **Rs 475.08**, while day AOV was **Rs 575.30**. Night delivery was more on time, **80.31%** at night and **66.58%** in the day. The night repeat rate was also high at **85.72%**. But refunds were higher at night: **2.72%** of GMV, compared with **1.81%** in the day.

The main problem is margin. Before fixed store cost, a night order makes **Rs 45.87**. But keeping 16 stores open for 56 nights costs **Rs 20,60,800**, which is **Rs 70.23 per night order**. After this cost, night margin becomes **-Rs 24.36 per order**. Night margin is negative in all four cities. Hyderabad is the weakest at **-Rs 54.67 per order**, and Bengaluru is closest to break-even at **-Rs 4.69 per order**.

Free delivery increased night orders per assigned user by **14.85%** in the experiment. But it did not clearly bring new night users, AOV was almost the same, and margin before store cost fell by **Rs 12.73 per assigned user**. The lift also faded from **36.57% in week 1** to almost **0% in week 8**.

My recommendation is to pause expansion, reduce night store cost, open fewer stores where volume is low, and test free delivery only for selected users or with a minimum order value. Night delivery should grow only after margin per order comes close to zero or becomes positive.

Customers like the service, but today there are not enough night orders to cover the fixed cost of keeping stores open.

## How I checked the data

I did not calculate answers directly from the raw file. First I checked the data quality.

- Raw order rows: **340,249**
- Duplicate rows removed: **3,702**
- Legacy UTC rows converted to IST: **102,224**
- City spelling rows corrected: **102,359**
- Test orders removed after duplicate removal: **900**
- Refund rows attached to original delivered orders: **10,005**
- Final delivered orders: **316,981**

The city names had many spellings for the same four cities, so I changed them to Bengaluru, Mumbai, Gurugram and Hyderabad.

The `legacy_pos` rows were in UTC time. I added 5 hours 30 minutes to convert them to IST. This was important because night is defined as **12:00 AM to 4:00 AM IST**. Without this fix, some night orders would be counted in the wrong time.

Refund rows had IDs ending with `-R` and came 6 hours after the original order. I attached each refund to its original order. I did not use the refund time to decide night or day, because that would move some refunds into the wrong period.

Cancelled orders were not used in the delivered-order answers.

## Answers to the 12 questions

| No. | Question | Answer |
|---:|---|---|
| 1 | Delivered orders after cleaning | **316,981** |
| 2 | Net GMV since launch by city | Bengaluru **Rs 3,21,23,771.74**; Mumbai **Rs 2,91,64,027.49**; Gurugram **Rs 1,70,17,372.66**; Hyderabad **Rs 1,68,15,852.52** |
| 3 | Night share since launch | **16.89%** - 29,343 of 173,726 orders |
| 4 | AOV | Night **Rs 475.08**; Day **Rs 575.30** |
| 5 | On-time delivery | Night **80.31%**; Day **66.58%** |
| 6 | Contribution margin per order | Night **-Rs 24.36**; Day **+Rs 94.88** |
| 7 | Night margin by city | Hyderabad **-Rs 54.67**; Gurugram **-Rs 53.49**; Mumbai **-Rs 12.34**; Bengaluru **-Rs 4.69** |
| 8 | Night repeat rate | **85.72%** |
| 9 | Refund rate as % of GMV | Night **2.72%**; Day **1.81%** |
| 10 | Duplicate rows removed | **3,702** |
| 11 | Raw UTC rows | **102,224** |
| 12 | Free-delivery experiment | Free delivery **0.7467** night orders per assigned user; Control **0.6501**; Lift **+14.85%** |

The notebook has the Python calculations. The SQL file has the same 12 answers written as SQL queries.

## Unit economics: why night loses money

For each order, I used this simple margin idea:

`Margin = 22% of GMV after discount and refund + delivery fee - rider cost - Rs 7 packaging - fixed night store cost`

For day orders, there is no extra fixed night store cost. For night orders, I added the cost of keeping night stores open: **Rs 2,300 per store per night**. There were **16 night stores** and **56 nights** since launch, so the total fixed night store cost was **Rs 20,60,800**.

Before this fixed store cost, night margin was **+Rs 45.87 per order**. This means one night order by itself is not bad. The problem is that the fixed cost is spread over only **29,343 night orders**, which is **Rs 70.23 per night order**. After subtracting it, night margin becomes **-Rs 24.36 per order**.

| City | Night margin per order |
|---|---:|
| Bengaluru | **-Rs 4.69** |
| Mumbai | **-Rs 12.34** |
| Gurugram | **-Rs 53.49** |
| Hyderabad | **-Rs 54.67** |

Bengaluru is closest to break-even because its night store cost is only **Rs 51.16 per night order**. Hyderabad is weakest because its night store cost is **Rs 101.80 per night order**. In simple words, Hyderabad has fewer night orders to cover the same type of fixed store cost.

In my city and hour-band table, night margin was negative in all four cities, while day margin was positive in every city and hour band. So this is not a problem in only one city. The present night volume is not enough for the present night cost.

## Free-delivery experiment

I checked whether the free-delivery and control groups were fair before comparing them.

- Assigned users: **42,000**
- Free delivery: **21,098 users**
- Control: **20,902 users**
- City mix check: **p = 0.492**
- Pre-launch orders per user: **3.408 free** and **3.414 control**, p = **0.826**
- Pre-launch GMV per user: **Rs 1,961.78 free** and **Rs 1,972.91 control**, p = **0.534**

The groups looked similar before launch, so the comparison is fair.

| Measure | Free delivery | Control | Reading |
|---|---:|---:|---|
| Conversion to night ordering | **21.53%** | **21.18%** | Difference is small, p = **0.377** |
| Night orders per assigned user | **0.7467** | **0.6501** | Lift **+14.85%** |
| Orders per converter | **3.4685** | **3.0703** | Existing users ordered more often |
| Night AOV | **Rs 475.54** | **Rs 474.54** | Almost the same, p = **0.707** |
| Margin before store cost per assigned user | **Rs 25.71** | **Rs 38.44** | Free delivery is worse by **Rs 12.73** |

The difference in night orders per assigned user was **+0.0966**, with a 95% confidence interval from **+0.0670 to +0.1262**. So the order increase looks real.

But the margin difference was **-Rs 12.73 per assigned user**, with a 95% confidence interval from **-Rs 14.35 to -Rs 11.12**. So the money loss also looks real.

The weekly lift was **36.57% in week 1**, but it slowly came down and was almost **0% in week 8**. This looks like a novelty effect: users tried free delivery in the beginning, but the extra ordering did not stay.

My reading is simple: free delivery made existing night users order more for some time, but it did not clearly bring new users, did not increase AOV, and cost more money than it earned. I would not continue free delivery for everyone.

## Dashboard

I made a Streamlit dashboard so the result can be checked with filters:

https://zippto-night-owl-sravani.streamlit.app/

The dashboard has filters for city, hour band, week, experiment group and night/day. All filter options stay visible as chips: selected options are purple and not-selected options are grey. It shows orders, AOV, net GMV, margin per order before fixed store cost, on-time percentage, refund rate, weekly trend, city margin and hour-band orders. The experiment is shown in one graph: bars show night orders, the black line shows margin/order before store cost, and hover shows AOV and refund rate. The drill-down has a city-share donut and separate city bars for each hour band with a black margin/order line; hover shows the exact values. The filtered data can also be downloaded as CSV.
I used a small summary file for the dashboard instead of uploading the full raw data to GitHub. The summary has **384 rows** and **173,726 orders**, which matches the since-launch delivered orders.

## Assumptions I used

- Night means **12:00 AM to 4:00 AM IST**.
- Since launch means on or after **28 September 2026**.
- Only cleaned delivered orders are used for the main answers.
- AOV means gross GMV divided by delivered orders.
- On-time uses each order's promised delivery minutes.
- Refund reverses 22% of the refunded GMV in the margin calculation.
- Delivery fee and discount are not refunded.
- Rider cost and packaging cost are treated as already spent.
- For the experiment, I compared margin before fixed store cost because the store cost is common for both groups.

These assumptions can change the exact margin a little, but they do not change my main answer because night margin is negative in every city and free delivery also reduced margin.
## Bonus checks

### Day halo

I checked whether night users also ordered more in the day. They did not. Night users made **3.44 day orders per user**, and non-night users also made **3.44 day orders per user**. The p-value was **0.9602**, so I cannot say there is a day halo.

I also checked the experiment. Free-delivery users increased by only **0.0392 day orders per user** more than control users, with p = **0.1252**. This is also not clear proof of extra day orders.

### Four-week night-order forecast

Weekly night orders were 3,946, 3,766, 3,791, 3,560, 3,538, 3,637, 3,567 and 3,538. The simple trend is about **51.6 fewer night orders per week**.

| Week starting | Forecast night orders | 95% range | Expected margin |
|---|---:|---:|---:|
| 23 Nov 2026 | 3,436 | 3,162 to 3,710 | -Rs 83,701 |
| 30 Nov 2026 | 3,384 | 3,091 to 3,678 | -Rs 82,434 |
| 7 Dec 2026 | 3,332 | 3,017 to 3,648 | -Rs 81,168 |
| 14 Dec 2026 | 3,281 | 2,942 to 3,620 | -Rs 79,925 |

![Night orders forecast](../outputs/bonus_forecast.png)

The range is wide because I only have 8 weekly totals, so I should not treat this forecast as exact. Still, at the current margin of **-Rs 24.36 per night order**, the forecast orders would lose money every week. This does not change my recommendation.

## My final recommendation

1. **Do not expand night delivery now.**
2. **Reduce fixed night cost first.** Open fewer stores in low-volume areas, especially Hyderabad and Gurugram.
3. **Protect Bengaluru and Mumbai first** because they are closer to break-even.
4. **Stop free delivery for everyone.** Test it only for selected users or with a minimum order value.
5. **Check night margin every week.** Expand only when night margin per order is close to zero or positive for a few weeks.

Customers clearly like night delivery. The repeat rate is high and delivery is more on time at night. But liking the service is not enough. At the present order volume and store cost, Zippto loses money on night orders.

## AI judgment

I used AI help in this project for planning the steps, understanding errors, writing and checking code, making the SQL version, building the dashboard and improving the report wording.

I did not blindly copy AI output. I typed the notebook, SQL and dashboard code step by step, ran each part, checked the output numbers, and compared the dashboard total with the notebook total. I also checked that the dashboard opened without login after deployment.

One place where AI was wrong: it first suggested changing `.dt.weekday` to `.dt.dayofweek`. My Pandas version still gave a warning/error with that name. After checking the warning again, I changed it to `.dt.day_of_week`, and then the dashboard data code ran without the warning.

Another check I did myself was the dashboard chart. The hour-band labels first showed wrong numbers, so I fixed the category axis and checked the labels again as `00-04`, `04-08`, `08-12`, `12-16`, `16-20` and `20-24`.

My learning is simple: AI can speed up the work, but I still have to run the code, read warnings, check totals and understand the business meaning before trusting the answer.