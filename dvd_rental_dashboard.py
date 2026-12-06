from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------
# Page setup and data loading
# ------------------------------------------------------------
st.set_page_config(
    page_title="DVD Rental Performance | July 2005",
    page_icon="🎬",
    layout="wide",
)

DATA_PATH = Path(__file__).with_name("dvd_july_2005.csv")

st.title("🎬 DVD Rental Performance Dashboard")
st.caption("July 2005 | Six store–category combinations | Management analysis")

uploaded_file = st.file_uploader(
    "Upload dvd_july_2005.csv if it is not in the same folder as this app",
    type=["csv"],
)

if uploaded_file is not None:
    raw = pd.read_csv(uploaded_file)
elif DATA_PATH.exists():
    raw = pd.read_csv(DATA_PATH)
else:
    st.info("Upload the supplied dvd_july_2005.csv file to display the dashboard.")
    st.stop()

required_columns = {
    "store_id", "category_name", "film_id", "film_title",
    "inventory_id", "rental_id", "customer_id"
}
missing = required_columns.difference(raw.columns)
if missing:
    st.error(f"The CSV is missing required columns: {', '.join(sorted(missing))}")
    st.stop()

# Each row represents an inventory copy/rental record. A blank rental_id
# indicates a stocked copy that had no rental during the period.
raw["rental_id"] = pd.to_numeric(raw["rental_id"], errors="coerce")
raw["customer_id"] = pd.to_numeric(raw["customer_id"], errors="coerce")

raw["choice"] = (
    "Store " + raw["store_id"].astype(str)
    + " – " + raw["category_name"].astype(str)
)

# Stable colors and a shared ordering are used throughout the dashboard.
color_map = {
    "Store 1 – Action": "#2563EB",
    "Store 1 – Comedy": "#0F766E",
    "Store 1 – Family": "#D97706",
    "Store 2 – Action": "#7C3AED",
    "Store 2 – Comedy": "#0891B2",
    "Store 2 – Family": "#DB2777",
}

summary = (
    raw.groupby(["store_id", "category_name", "choice"], as_index=False)
    .agg(
        rentals=("rental_id", "count"),
        copies=("inventory_id", "nunique"),
        customers=("customer_id", "nunique"),
    )
)
summary["rentals_per_copy"] = summary["rentals"] / summary["copies"]
summary = summary.sort_values("rentals", ascending=False).reset_index(drop=True)
choice_order = summary["choice"].tolist()

# Use the same ranking basis for the two finalists in visualizations 4 and 5.
finalists = summary.head(2)["choice"].tolist()
leader_choice, alternative_choice = finalists[0], finalists[1]

def get_choice_rows(choice):
    return raw.loc[raw["choice"] == choice].copy()

def film_summary(choice):
    subset = get_choice_rows(choice)
    return (
        subset.groupby(["film_id", "film_title"], as_index=False)
        .agg(
            rentals=("rental_id", "count"),
            copies=("inventory_id", "nunique"),
        )
        .sort_values(["rentals", "film_title"], ascending=[False, True])
        .reset_index(drop=True)
    )

def tied_top_films(choice):
    films = film_summary(choice)
    max_rentals = films["rentals"].max()
    return films.loc[films["rentals"] == max_rentals].copy()

def color_for(choice):
    return color_map.get(choice, "#64748B")

# ------------------------------------------------------------
# Key findings
# ------------------------------------------------------------
top = summary.iloc[0]
second = summary.iloc[1]
best_efficiency = summary.loc[summary["rentals_per_copy"].idxmax()]
volume_gap = int(top["rentals"] - second["rentals"])
volume_gap_pct = volume_gap / second["rentals"] * 100

c1, c2, c3 = st.columns(3)
c1.metric("Most rentals", f'{int(top["rentals"])}', top["choice"])
c2.metric(
    "Highest rentals per copy",
    f'{best_efficiency["rentals_per_copy"]:.3f}',
    best_efficiency["choice"],
)
c3.metric("Volume lead over runner-up", f"+{volume_gap}", f"{volume_gap_pct:.1f}%")

st.divider()

# ------------------------------------------------------------
# 1. Total July rentals
# ------------------------------------------------------------
st.subheader("1. Store 1 – Action led July rental demand")
fig1 = px.bar(
    summary,
    x="choice",
    y="rentals",
    color="choice",
    color_discrete_map=color_map,
    category_orders={"choice": choice_order},
    text="rentals",
    labels={"choice": "Store and category", "rentals": "July rentals"},
)
fig1.update_traces(textposition="outside", cliponaxis=False, showlegend=False)
fig1.update_layout(
    xaxis_title="Store and category",
    yaxis_title="Total July rentals",
    yaxis=dict(rangemode="tozero"),
    margin=dict(t=25, b=80),
)
st.plotly_chart(fig1, use_container_width=True)
st.caption(
    f'{leader_choice} recorded {int(top["rentals"])} rentals, '
    f'{volume_gap} more than {alternative_choice}.'
)

# ------------------------------------------------------------
# 2. Rentals per stocked copy
# ------------------------------------------------------------
st.subheader("2. Store 1 – Family had the highest rentals per stocked copy")
fig2 = px.bar(
    summary,
    x="choice",
    y="rentals_per_copy",
    color="choice",
    color_discrete_map=color_map,
    category_orders={"choice": choice_order},
    text=summary["rentals_per_copy"].map(lambda x: f"{x:.3f}"),
    labels={
        "choice": "Store and category",
        "rentals_per_copy": "Rentals per stocked copy",
    },
)
fig2.update_traces(textposition="outside", cliponaxis=False, showlegend=False)
fig2.update_layout(
    xaxis_title="Store and category",
    yaxis_title="July rentals per distinct stocked copy",
    yaxis=dict(rangemode="tozero"),
    margin=dict(t=25, b=80),
)
st.plotly_chart(fig2, use_container_width=True)
st.caption(
    "Denominator = distinct inventory_id values, including copies with zero rentals. "
    "The six choices retain the same colors and order as Chart 1."
)

# ------------------------------------------------------------
# 3. Distinct customers
# ------------------------------------------------------------
st.subheader("3. Store 1 – Action reached the broadest distinct customer base")
fig3 = px.bar(
    summary,
    x="choice",
    y="customers",
    color="choice",
    color_discrete_map=color_map,
    category_orders={"choice": choice_order},
    text="customers",
    labels={"choice": "Store and category", "customers": "Distinct customers"},
)
fig3.update_traces(textposition="outside", cliponaxis=False, showlegend=False)
fig3.update_layout(
    xaxis_title="Store and category",
    yaxis_title="Distinct customers in July",
    yaxis=dict(rangemode="tozero"),
    margin=dict(t=25, b=80),
)
st.plotly_chart(fig3, use_container_width=True)
st.caption(
    "A customer is counted once within each store–category combination, "
    "regardless of how many films they rented there."
)

# ------------------------------------------------------------
# 4. Top-three title concentration
# ------------------------------------------------------------
st.subheader("4. The leading choices relied on a broad spread of titles")
concentration_rows = []
title_notes = {}

for choice in finalists:
    films = film_summary(choice)
    # Exactly three titles are selected. If a tie crosses the third-place
    # cutoff, film_title alphabetical order is the transparent tie-break.
    top_three = films.head(3)
    total_rentals = int(films["rentals"].sum())
    top_three_rentals = int(top_three["rentals"].sum())
    remaining_rentals = total_rentals - top_three_rentals
    top_three_pct = top_three_rentals / total_rentals * 100
    remaining_pct = remaining_rentals / total_rentals * 100

    concentration_rows.append({
        "choice": choice,
        "Top 3 films": top_three_pct,
        "All remaining films": remaining_pct,
    })
    title_notes[choice] = ", ".join(
        f'{row.film_title} ({int(row.rentals)} rentals)'
        for row in top_three.itertuples()
    )

conc = pd.DataFrame(concentration_rows)
fig4 = go.Figure()
for choice in finalists:
    row = conc.loc[conc["choice"] == choice].iloc[0]
    fig4.add_trace(go.Bar(
        y=[choice],
        x=[row["Top 3 films"]],
        name="Three most-rented films",
        orientation="h",
        marker_color=color_for(choice),
        text=[f'Top 3: {row["Top 3 films"]:.1f}%'],
        textposition="inside",
        showlegend=(choice == finalists[0]),
    ))
    fig4.add_trace(go.Bar(
        y=[choice],
        x=[row["All remaining films"]],
        name="All remaining films",
        orientation="h",
        marker_color="#CBD5E1",
        text=[f'Remaining: {row["All remaining films"]:.1f}%'],
        textposition="inside",
        showlegend=(choice == finalists[0]),
    ))
fig4.update_layout(
    barmode="stack",
    xaxis_title="Share of all July rentals (%)",
    yaxis_title="Finalist",
    xaxis=dict(range=[0, 100]),
    legend_title="Rental contribution",
    margin=dict(t=20, b=30),
)
st.plotly_chart(fig4, use_container_width=True)

for choice in finalists:
    st.markdown(f"**{choice}:** {title_notes[choice]}")

st.caption(
    "The chart uses exactly three titles per finalist. Where titles tie at the "
    "third-place cutoff, titles are ordered alphabetically to make the selection reproducible."
)

# ------------------------------------------------------------
# 5. Sensitivity test: remove each finalist's most-rented film(s)
# ------------------------------------------------------------
st.subheader("5. Does the recommendation survive without the top hit?")
st.write(
    "Turn off a checkbox to remove the most-rented film title(s) from that finalist. "
    "Both rentals and inventory copies for those film(s) are removed before the "
    "rentals-per-copy rate is recalculated."
)

controls = st.columns(2)
include_top = {}
for i, choice in enumerate(finalists):
    leaders = tied_top_films(choice)
    leader_names = ", ".join(leaders["film_title"].tolist())
    include_top[choice] = controls[i].checkbox(
        f"Include most-rented title(s) for {choice}",
        value=True,
        key=f"include_top_{i}",
        help=f"Most-rented title(s): {leader_names}",
    )
    controls[i].caption(f"Top title(s): {leader_names}")

sensitivity_rows = []
for choice in finalists:
    subset = get_choice_rows(choice)
    leaders = tied_top_films(choice)
    if not include_top[choice]:
        subset = subset.loc[~subset["film_id"].isin(leaders["film_id"])]

    rentals = int(subset["rental_id"].count())
    copies = int(subset["inventory_id"].nunique())
    rate = rentals / copies if copies else 0
    sensitivity_rows.append({
        "choice": choice,
        "rentals": rentals,
        "copies": copies,
        "rentals_per_copy": rate,
    })

sensitivity = pd.DataFrame(sensitivity_rows)
sensitivity_order = sensitivity.sort_values(
    "rentals_per_copy", ascending=False
)["choice"].tolist()

fig5 = px.bar(
    sensitivity,
    x="choice",
    y="rentals_per_copy",
    color="choice",
    color_discrete_map=color_map,
    category_orders={"choice": sensitivity_order},
    text=sensitivity["rentals_per_copy"].map(lambda x: f"{x:.3f}"),
    hover_data={"rentals": True, "copies": True, "rentals_per_copy": ":.3f"},
    labels={
        "choice": "Finalist",
        "rentals_per_copy": "Rentals per stocked copy",
        "rentals": "Remaining July rentals",
        "copies": "Remaining distinct copies",
    },
)
fig5.update_traces(textposition="outside", cliponaxis=False, showlegend=False)
fig5.update_layout(
    xaxis_title="Finalist",
    yaxis_title="Remaining July rentals per remaining stocked copy",
    yaxis=dict(rangemode="tozero"),
    margin=dict(t=20, b=60),
)
st.plotly_chart(fig5, use_container_width=True)

st.dataframe(
    sensitivity.assign(
        rentals_per_copy=sensitivity["rentals_per_copy"].map(lambda x: round(x, 3))
    ).rename(columns={
        "choice": "Finalist",
        "rentals": "Remaining rentals",
        "copies": "Remaining copies",
        "rentals_per_copy": "Rentals per copy",
    }),
    hide_index=True,
    use_container_width=True,
)

ranked = sensitivity.sort_values("rentals_per_copy", ascending=False)
if ranked.iloc[0]["choice"] != leader_choice:
    st.warning(
        f'Ranking changes under the selected settings: {ranked.iloc[0]["choice"]} '
        f'now leads on rentals per copy. This suggests the original efficiency result '
        f'is sensitive to the excluded hit title(s). Management should examine the '
        f'broader catalogue and replacement-title opportunities before shifting the budget.'
    )
else:
    st.success(
        f'{leader_choice} remains ahead on rentals per copy under the selected settings. '
        f'The recommendation is more resilient to the exclusion test.'
    )

st.divider()
st.markdown(
    "**Management takeaway:** Store 1 – Action is the volume and customer-reach leader. "
    "Store 1 – Family is marginally more efficient per stocked copy before the sensitivity "
    "test. Use the final control to test whether that small efficiency edge depends on "
    "the top-performing title(s)."
)
st.caption(
    "Method: rentals = non-null rental_id records; stocked copies = distinct inventory_id; "
    "customers = distinct non-null customer_id within each store–category combination."
)
