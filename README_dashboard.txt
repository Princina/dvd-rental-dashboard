DVD Rental Performance Dashboard

Files
- dvd_rental_dashboard.py: Streamlit dashboard with five visualizations.
- dvd_july_2005.csv: source data (keep in the same folder as the Python file).
- requirements.txt: Python packages.

Run locally
1. Install Python 3.9 or newer.
2. Open a terminal in the folder containing these files.
3. Run: pip install -r requirements.txt
4. Run: streamlit run dvd_rental_dashboard.py
5. Streamlit will open the dashboard in your browser.

If the CSV is not in the same folder, use the upload control at the top of the dashboard.

Method
- Rentals: count of non-null rental_id records.
- Stocked copies: distinct inventory_id values, including copies with no rentals.
- Customers: distinct non-null customer_id values within each store/category.
- Chart 4 selects exactly three titles; ties at the third-place cutoff are broken alphabetically.
- Chart 5 excludes all titles tied for the highest rental count in a finalist when its checkbox is turned off. It removes both those titles' rental records and inventory copies before recalculating rentals per copy.
