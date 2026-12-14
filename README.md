# Nassau Candy shipping analysis

[Research PDF](Research_Paper.pdf) · [Government brief PDF](Executive_Summary.pdf) · [Technical documentation](Technical_Documentation.md)

[Research paper](Research_Paper.md) · [Executive summary](Executive_Summary.md) · [State results](results/State.csv) · [Regional results](results/Region.csv)

Across 8,389 distinct US order IDs, recorded time to dispatch averages 1,321.85 days. Even Same Day orders show gaps of several years. Verify the source dates before making carrier decisions.

## Windows quick start

[Download the project ZIP](https://github.com/Adan-jpj/nassau-candy-shipping./archive/refs/heads/main.zip) and extract it. With Python 3.11 on Windows, double-click Run_Dashboard.bat. The first run downloads dependencies and creates a private virtual environment in this folder. The browser opens on the built-in route analysis. To exercise all four tabs without the private source file, select **Try all filters with simulated orders** in the sidebar. This generates 720 fictional orders for demonstration. Clear the checkbox to restore the measured results. Switch to US map or Shipping modes, or select your CSV to use all four modules. Internet access may be needed for map boundaries.

Manual launch from the extracted folder in a Python 3.11 environment

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

The reports describe Nassau_Candy.csv..csv. Source records are excluded from Git for privacy. Select your CSV in the uploader or save a local copy as Nassau_Candy.csv beside app.py. For a new CSV, use the dashboard upload control. Use DD-MM-YYYY dates and the same headers. The scope is US orders. Do not publish customer records publicly.

Run `python test_dashboard.py` to exercise the dashboard with synthetic orders and check published totals. The Windows launcher uses the interpreter at `.venv\\Scripts\\python.exe` inside the extracted project folder.

## Submission guide

- Submit Research_Paper.pdf for methods, figures, leaderboards and recommendations.
- Submit Executive_Summary.pdf as the one-page government brief.
- The Streamlit entry point is app.py. Use Python 3.11 and requirements.txt. A source repository link opens the code. Only a running Streamlit instance provides a live dashboard URL.
- Technical_Documentation.md covers the source fields, factory coordinates, product assignments, definitions and validation results.
- Keep the original source CSV private. Use simulated orders when demonstrating the dashboard on a public server.

## Acceptance checks for the original CSV

- Defaults should give 8,389 orders, 1,321.85 mean days, 1,274 median days and 42.15% flagged.
- State rankings should have 54 routes at minimum 30, and 177 at minimum 1.
- Same Day should give 440 orders. Washington alone should give 432.
- Set the threshold to 1,642 and confirm 0% flagged.
- Check the map, switch to regional rankings, export the CSV, and select orders on the timeline.

The recorded dates require verification before operational use. See Research_Paper.md for methodology and limitations.

## Included results

The app opens with aggregate results from 8,389 US order IDs. State.csv and Region.csv contain precomputed statistics, with DelayPct measured above 1,274 days. Upload the original CSV to enable order-level features. No customer rows are included in this repository.
