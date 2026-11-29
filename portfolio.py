"""
Portfolio Tracker
-----------------
Tracks holdings, calculates invested capital and current market value,
and exports a detailed report to portfolio_summary.csv.

Run with sample prices (no extra packages):
    python portfolio.py

Run with live prices (requires internet and yfinance):
    pip install yfinance
    python portfolio.py --live
"""

import argparse
import csv
from datetime import datetime

# Edit this dictionary to match your own portfolio.
# Shares = number of shares held; purchase_price = average price paid per share.
PORTFOLIO = {
    "AAPL": {"shares": 5, "purchase_price": 180.00},
    "MSFT": {"shares": 3, "purchase_price": 390.00},
    "GOOGL": {"shares": 4, "purchase_price": 145.00},
    "NVDA": {"shares": 2, "purchase_price": 120.00},
    "AMZN": {"shares": 3, "purchase_price": 175.00},
}

# Illustrative prices used by default so the program works without internet.
# Replace these with prices from your sample price CSV if you have one.
SAMPLE_PRICES = {
    "AAPL": 195.00,
    "MSFT": 420.00,
    "GOOGL": 160.00,
    "NVDA": 135.00,
    "AMZN": 185.00,
}


def get_sample_prices(tickers):
    """Return sample prices for the requested ticker symbols."""
    missing = [ticker for ticker in tickers if ticker not in SAMPLE_PRICES]
    if missing:
        raise ValueError(
            "No sample price configured for: " + ", ".join(missing)
            + ". Add the ticker and its price to SAMPLE_PRICES or use --live."
        )
    return {ticker: SAMPLE_PRICES[ticker] for ticker in tickers}


def get_live_prices(tickers):
    """Fetch the latest available prices using yfinance."""
    try:
        import yfinance as yf
    except ImportError as exc:
        raise SystemExit(
            "Live pricing requires yfinance. Install it with: pip install yfinance"
        ) from exc

    prices = {}
    for ticker in tickers:
        try:
            history = yf.Ticker(ticker).history(period="1d")
            if history.empty:
                raise ValueError("No price data returned")
            prices[ticker] = float(history["Close"].dropna().iloc[-1])
        except Exception as exc:
            raise RuntimeError(f"Could not retrieve a price for {ticker}: {exc}") from exc
    return prices


def build_summary(portfolio, prices):
    """Calculate per-position values and portfolio totals."""
    rows = []
    total_invested = 0.0
    total_market_value = 0.0

    for ticker, holding in portfolio.items():
        shares = float(holding["shares"])
        purchase_price = float(holding["purchase_price"])
        current_price = float(prices[ticker])

        invested = shares * purchase_price
        market_value = shares * current_price
        gain_loss = market_value - invested

        total_invested += invested
        total_market_value += market_value

        rows.append({
            "Ticker": ticker,
            "Shares": shares,
            "Purchase Price": purchase_price,
            "Current Price": current_price,
            "Invested Capital": invested,
            "Current Market Value": market_value,
            "Gain/Loss": gain_loss,
            "Return (%)": (gain_loss / invested * 100) if invested else 0.0,
        })

    return rows, total_invested, total_market_value


def write_summary_csv(rows, total_invested, total_market_value, filename):
    """Write position details and portfolio totals using Python's csv module."""
    fieldnames = [
        "Ticker", "Shares", "Purchase Price", "Current Price",
        "Invested Capital", "Current Market Value", "Gain/Loss", "Return (%)"
    ]

    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                key: round(value, 2) if isinstance(value, float) else value
                for key, value in row.items()
            })

        writer.writerow({})
        writer.writerow({
            "Ticker": "TOTAL",
            "Invested Capital": round(total_invested, 2),
            "Current Market Value": round(total_market_value, 2),
            "Gain/Loss": round(total_market_value - total_invested, 2),
            "Return (%)": round(
                ((total_market_value - total_invested) / total_invested * 100)
                if total_invested else 0.0, 2
            ),
        })


def main():
    parser = argparse.ArgumentParser(description="Track your stock portfolio.")
    parser.add_argument(
        "--live", action="store_true",
        help="Fetch current prices using yfinance instead of sample prices."
    )
    parser.add_argument(
        "--output", default="portfolio_summary.csv",
        help="Output CSV filename (default: portfolio_summary.csv)."
    )
    args = parser.parse_args()

    tickers = list(PORTFOLIO)
    prices = get_live_prices(tickers) if args.live else get_sample_prices(tickers)

    rows, invested, market_value = build_summary(PORTFOLIO, prices)
    write_summary_csv(rows, invested, market_value, args.output)

    print("\nPORTFOLIO SUMMARY")
    print("-" * 60)
    for row in rows:
        print(
            f"{row['Ticker']:6} | Shares: {row['Shares']:>6g} | "
            f"Invested: ${row['Invested Capital']:>9,.2f} | "
            f"Market value: ${row['Current Market Value']:>9,.2f}"
        )
    print("-" * 60)
    print(f"Total invested capital : ${invested:,.2f}")
    print(f"Current market value   : ${market_value:,.2f}")
    print(f"Total gain/loss        : ${market_value - invested:,.2f}")
    print(f"CSV saved to           : {args.output}")
    print(f"Price mode             : {'LIVE (yfinance)' if args.live else 'SAMPLE'}")
    print(f"Generated              : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    main()
