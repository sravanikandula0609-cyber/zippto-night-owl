-- Zippto Night Owl SQL queries
-- I used SQLite syntax here. The raw CSV files are imported as
-- orders, stores and experiment_assignment tables.
-- Night means 00:00 to 04:00 IST.
-- Since launch means on or after 28 Sep 2026.

-- First I fix city names and time.
-- app time is already IST. legacy_pos time is UTC,
-- so I add 5 hours 30 minutes for legacy_pos rows.
-- Then I keep one row per order_id and remove test orders.
CREATE TEMP TABLE cleaned AS
WITH norm AS (
    SELECT *,
        CASE lower(trim(city))
            WHEN 'bengaluru' THEN 'Bengaluru'
            WHEN 'bangalore' THEN 'Bengaluru'
            WHEN 'blr' THEN 'Bengaluru'
            WHEN 'mumbai' THEN 'Mumbai'
            WHEN 'bombay' THEN 'Mumbai'
            WHEN 'gurugram' THEN 'Gurugram'
            WHEN 'gurgaon' THEN 'Gurugram'
            WHEN 'hyderabad' THEN 'Hyderabad'
            WHEN 'hyd' THEN 'Hyderabad'
            ELSE city
        END AS city_clean,
        CASE
            WHEN source_system = 'legacy_pos'
            THEN datetime(
                replace(created_at, 'Z', ''),
                '+5 hours', '+30 minutes'
            )
            ELSE datetime(created_at)
        END AS ts_ist,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY created_at
        ) AS rn
    FROM orders
)
SELECT *
FROM norm
WHERE rn = 1
  AND is_test = 'False';

-- For the business answers I use delivered orders only.
CREATE TEMP TABLE delivered AS
SELECT *,
    CAST(strftime('%H', ts_ist) AS INTEGER) AS hour_ist,
    CASE
        WHEN CAST(strftime('%H', ts_ist) AS INTEGER) < 4
        THEN 1 ELSE 0
    END AS is_night,
    CASE
        WHEN ts_ist >= '2026-09-28 00:00:00'
        THEN 1 ELSE 0
    END AS since_launch
FROM cleaned
WHERE status = 'DELIVERED';

-- Refunds belong to the original order.
-- I remove -R from the refund ID and join it back,
-- so the refund uses the original order's city and time.
CREATE TEMP TABLE refunds AS
SELECT
    r.order_id AS refund_id,
    substr(r.order_id, 1, length(r.order_id) - 2)
        AS base_order_id,
    -CAST(r.gmv AS REAL) AS refund_amount,
    d.city_clean,
    d.is_night,
    d.since_launch
FROM cleaned r
JOIN delivered d
  ON d.order_id =
     substr(r.order_id, 1, length(r.order_id) - 2)
WHERE r.status = 'REFUNDED';

-- Q1. Delivered orders after cleaning, all 16 weeks
SELECT COUNT(*) AS delivered_orders
FROM delivered;

-- Q2. Net GMV by city since launch
-- Net GMV means delivered GMV minus refunds.
WITH gmv AS (
    SELECT city_clean, SUM(CAST(gmv AS REAL)) AS gross_gmv
    FROM delivered
    WHERE since_launch = 1
    GROUP BY city_clean
),
refund AS (
    SELECT city_clean, SUM(refund_amount) AS refund_total
    FROM refunds
    WHERE since_launch = 1
    GROUP BY city_clean
)
SELECT
    g.city_clean,
    ROUND(g.gross_gmv - COALESCE(r.refund_total, 0), 2)
        AS net_gmv
FROM gmv g
LEFT JOIN refund r
  ON r.city_clean = g.city_clean
ORDER BY net_gmv DESC;

-- Q3. Night share of delivered orders since launch
SELECT
    SUM(is_night) AS night_orders,
    COUNT(*) AS total_orders,
    ROUND(100.0 * SUM(is_night) / COUNT(*), 2)
        AS night_share_pct
FROM delivered
WHERE since_launch = 1;

-- Q4. Average order value, night vs day, since launch
SELECT
    CASE WHEN is_night = 1 THEN 'Night' ELSE 'Day' END
        AS period,
    COUNT(*) AS orders,
    ROUND(AVG(CAST(gmv AS REAL)), 2) AS aov
FROM delivered
WHERE since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;

-- Q5. On-time rate, night vs day, since launch
-- On time means delivered minutes is not more than promised.
SELECT
    CASE WHEN is_night = 1 THEN 'Night' ELSE 'Day' END
        AS period,
    COUNT(*) AS orders_with_time,
    ROUND(
        100.0 * AVG(
            CASE
                WHEN CAST(delivered_minutes AS REAL)
                     <= CAST(promised_minutes AS REAL)
                THEN 1.0 ELSE 0.0
            END
        ),
        2
    ) AS on_time_pct
FROM delivered
WHERE since_launch = 1
  AND delivered_minutes IS NOT NULL
  AND delivered_minutes <> ''
GROUP BY is_night
ORDER BY is_night DESC;

-- For Q6 and Q7 I first make margin before store cost.
-- Revenue is 22% of GMV after discount, plus delivery fee.
-- A refund reverses 22% of the refunded GMV.
-- Rider and packaging costs were already spent,
-- so I do not remove them for a refund.
CREATE TEMP TABLE order_margin AS
SELECT
    d.*,
    COALESCE(r.refund_amount, 0) AS refund_amount,
    CASE
        WHEN d.hour_ist BETWEEN 0 AND 3 THEN 58
        WHEN d.hour_ist BETWEEN 4 AND 5 THEN 42
        WHEN d.hour_ist BETWEEN 6 AND 21 THEN 34
        ELSE 42
    END AS rider_cost,
    0.22 * (
        CAST(d.gmv AS REAL)
        - CAST(d.discount_amount AS REAL)
        - COALESCE(r.refund_amount, 0)
    )
    + CAST(d.delivery_fee AS REAL)
    - CASE
        WHEN d.hour_ist BETWEEN 0 AND 3 THEN 58
        WHEN d.hour_ist BETWEEN 4 AND 5 THEN 42
        WHEN d.hour_ist BETWEEN 6 AND 21 THEN 34
        ELSE 42
      END
    - 7 AS margin_before_store
FROM delivered d
LEFT JOIN refunds r
  ON r.base_order_id = d.order_id;

-- Q6. Contribution margin per order, night vs day
-- Night store cost is Rs 2,300 per store per night.
-- There are 16 night stores and 56 nights since launch.
SELECT
    CASE WHEN is_night = 1 THEN 'Night' ELSE 'Day' END
        AS period,
    COUNT(*) AS orders,
    ROUND(AVG(margin_before_store), 2)
        AS margin_before_store_per_order,
    ROUND(
        (
            SUM(margin_before_store)
            - CASE
                WHEN is_night = 1
                THEN 16 * 56 * 2300
                ELSE 0
              END
        ) / COUNT(*),
        2
    ) AS contribution_margin_per_order
FROM order_margin
WHERE since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;

-- Q7. Night contribution margin by city
-- Each city has 4 night-enabled stores.
SELECT
    city_clean,
    COUNT(*) AS night_orders,
    ROUND(AVG(margin_before_store), 2)
        AS margin_before_store_per_order,
    ROUND(
        (SUM(margin_before_store) - 4 * 56 * 2300)
        / COUNT(*),
        2
    ) AS contribution_margin_per_order
FROM order_margin
WHERE since_launch = 1
  AND is_night = 1
GROUP BY city_clean
ORDER BY contribution_margin_per_order;

-- Q8. Repeat rate among night customers since launch
WITH night_customers AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM delivered
    WHERE since_launch = 1
      AND is_night = 1
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        AS repeat_customers,
    ROUND(
        100.0
        * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS repeat_rate_pct
FROM night_customers;

-- Q9. Refund rate as a percentage of GMV
WITH gmv AS (
    SELECT
        is_night,
        SUM(CAST(gmv AS REAL)) AS gross_gmv
    FROM delivered
    WHERE since_launch = 1
    GROUP BY is_night
),
refund AS (
    SELECT is_night, SUM(refund_amount) AS refund_total
    FROM refunds
    WHERE since_launch = 1
    GROUP BY is_night
)
SELECT
    CASE WHEN g.is_night = 1 THEN 'Night' ELSE 'Day' END
        AS period,
    ROUND(g.gross_gmv, 2) AS gross_gmv,
    ROUND(COALESCE(r.refund_total, 0), 2) AS refunds,
    ROUND(
        100.0 * COALESCE(r.refund_total, 0) / g.gross_gmv,
        2
    ) AS refund_rate_pct
FROM gmv g
LEFT JOIN refund r
  ON r.is_night = g.is_night
ORDER BY g.is_night DESC;

-- Q10. Duplicate rows removed
-- Raw rows minus unique order IDs.
SELECT
    COUNT(*) AS raw_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id)
        AS duplicate_rows_removed
FROM orders;

-- Q11. Raw rows with UTC timestamps
-- These are the legacy_pos rows ending with Z.
SELECT COUNT(*) AS utc_rows
FROM orders
WHERE source_system = 'legacy_pos'
  AND created_at LIKE '%Z';

-- Q12. Free-delivery experiment since launch
-- I keep every assigned user, even users with zero
-- night orders, because the denominator is assigned users.
WITH per_user AS (
    SELECT
        e.experiment_group,
        e.customer_id,
        COUNT(d.order_id) AS night_orders
    FROM experiment_assignment e
    LEFT JOIN delivered d
      ON d.customer_id = e.customer_id
     AND d.since_launch = 1
     AND d.is_night = 1
    GROUP BY e.experiment_group, e.customer_id
),
summary AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders) AS night_orders,
        AVG(night_orders) AS orders_per_assigned_user
    FROM per_user
    GROUP BY experiment_group
)
SELECT
    experiment_group,
    assigned_users,
    night_orders,
    ROUND(orders_per_assigned_user, 4)
        AS orders_per_assigned_user,
    ROUND(
        100.0 * (
            orders_per_assigned_user
            / (
                SELECT orders_per_assigned_user
                FROM summary
                WHERE experiment_group = 'control'
            )
            - 1
        ),
        2
    ) AS pct_vs_control
FROM summary
ORDER BY experiment_group;