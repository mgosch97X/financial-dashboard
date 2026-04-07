import sqlite3
import pandas as pd

conn = sqlite3.connect("stocks.db")

def run_query(name, sql):
    print(f"\n{'='*60}")
    print(f"QUERY: {name}")
    print(f"{'='*60}")
    result = pd.read_sql_query(sql, conn)
    print(result.head(15))
    # Save each result to CSV for Tableau
    filename = f"output_{name.lower().replace(' ', '_')}.csv"
    result.to_csv(filename, index=False)
    print(f"Saved to {filename}")
    return result
run_query("Moving Averages", """
    SELECT
        ticker,
        sector,
        date,
        close,
        AVG(close) OVER (
            PARTITION BY ticker
            ORDER BY date
            ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
        ) AS ma_30,
        AVG(close) OVER (
            PARTITION BY ticker
            ORDER BY date
            ROWS BETWEEN 89 PRECEDING AND CURRENT ROW
        ) AS ma_90
    FROM stock_prices
    ORDER BY ticker, date
""")
run_query("Volatility", """
    WITH daily_returns AS (
        SELECT
            ticker,
            sector,
            date,
            close,
            (close - LAG(close) OVER (PARTITION BY ticker ORDER BY date))
            / LAG(close) OVER (PARTITION BY ticker ORDER BY date) AS daily_return
        FROM stock_prices
    )
    SELECT
        ticker,
        sector,
        ROUND(AVG(daily_return) * 100, 4) AS avg_daily_return_pct,
        ROUND(AVG(daily_return) * 252 * 100, 2) AS annualized_return_pct,
        COUNT(*) AS trading_days
    FROM daily_returns
    WHERE daily_return IS NOT NULL
    GROUP BY ticker, sector
    ORDER BY annualized_return_pct DESC
""")
run_query("Monthly Performance", """
    WITH monthly AS (
        SELECT
            ticker,
            sector,
            STRFTIME('%Y-%m', date) AS month,
            MIN(close) AS month_open,
            MAX(date) AS last_day
        FROM stock_prices
        GROUP BY ticker, STRFTIME('%Y-%m', date)
    ),
    monthly_returns AS (
        SELECT
            m.ticker,
            m.sector,
            m.month,
            ROUND((sp.close - m.month_open) / m.month_open * 100, 2) AS monthly_return_pct
        FROM monthly m
        JOIN stock_prices sp ON sp.ticker = m.ticker AND sp.date = m.last_day
    )
    SELECT *
    FROM monthly_returns
    ORDER BY ticker, month
""")
run_query("Volume Anomalies", """
    WITH vol_avg AS (
        SELECT
            ticker,
            date,
            volume,
            close,
            AVG(volume) OVER (
                PARTITION BY ticker
                ORDER BY date
                ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
            ) AS avg_volume_20d
        FROM stock_prices
    )
    SELECT
        ticker,
        date,
        volume,
        CAST(avg_volume_20d AS INTEGER) AS avg_volume_20d,
        ROUND(CAST(volume AS REAL) / avg_volume_20d, 2) AS volume_ratio
    FROM vol_avg
    WHERE volume > avg_volume_20d * 2
    ORDER BY volume_ratio DESC
    LIMIT 30
""")
run_query("Sector Comparison", """
    WITH sector_data AS (
        SELECT
            sector,
            ticker,
            MIN(CASE WHEN date = (SELECT MIN(date) FROM stock_prices) THEN close END) AS first_close,
            MAX(CASE WHEN date = (SELECT MAX(date) FROM stock_prices) THEN close END) AS last_close
        FROM stock_prices
        GROUP BY sector, ticker
    )
    SELECT
        sector,
        COUNT(*) AS num_stocks,
        ROUND(AVG((last_close - first_close) / first_close * 100), 2) AS avg_total_return_pct
    FROM sector_data
    GROUP BY sector
    ORDER BY avg_total_return_pct DESC
""")
conn.close()
print("\nAll queries complete. CSV files ready for Tableau.")