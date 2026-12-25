# Build the Zippto Night Delivery dashboard using Streamlit and Plotly.
import streamlit as st
import pandas as pd
import plotly.express as px
from utils import (
    load_data,
    calculate_overview,
    calculate_experiment_metrics,
    calculate_filtered_dashboard
)


# Configure the dashboard page.
st.set_page_config(
    page_title="Zippto Night Delivery Analytics",
    page_icon="🌙",
    layout="wide"
)

# Apply a simple dashboard title and description.
st.title("🌙 Zippto Night Delivery Analytics")
st.caption("Business performance, unit economics and free-delivery experiment | Launch: 28 Sep 2026")


# Load all exported datasets.
@st.cache_data
def get_dashboard_data():
    return load_data()


try:
    data = get_dashboard_data()

    orders = data["orders"]
    hourly = data["hourly"]
    day_night = data["day_night"]
    city = data["city"]
    experiment = data["experiment"]
    weekly_summary = data["weekly_summary"]
    weekly_tests = data["weekly_tests"]

except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()


# Calculate overview and experiment metrics.
overview = calculate_overview(orders, day_night)
experiment_metrics = calculate_experiment_metrics(experiment)

# Standardize experiment group labels for reliable filtering.
experiment_metrics["experiment_group"] = (
    experiment_metrics["experiment_group"].str.lower()
)



# ---------------------------------------------------------
# GLOBAL DASHBOARD FILTERS
# ---------------------------------------------------------

st.sidebar.header("Dashboard Filters")

city_options = ["All"] + sorted(orders["city"].dropna().unique().tolist())

selected_city = st.sidebar.selectbox(
    "City",
    city_options
)

selected_hour_band = st.sidebar.selectbox(
    "Hour Band",
    ["All", "Night (00–03)", "Day (04–23)"]
)

orders["order_date"] = pd.to_datetime(orders["order_date"])

launch_orders = orders[
    (orders["order_date"] >= pd.Timestamp("2026-09-28")) &
    (orders["status"].str.upper() == "DELIVERED")
].copy()

launch_orders["week_number"] = (
    (launch_orders["order_date"] - pd.Timestamp("2026-09-28")).dt.days // 7
) + 1

week_options = ["All"] + sorted(
    launch_orders["week_number"].dropna().unique().astype(int).tolist()
)

selected_week = st.sidebar.selectbox(
    "Experiment Week",
    week_options
)

selected_experiment_group = st.sidebar.selectbox(
    "Experiment Group",
    ["All", "Control", "Free Delivery"]
)

filtered_dashboard = calculate_filtered_dashboard(
    orders=orders,
    experiment=experiment,
    selected_city=selected_city,
    selected_hour_band=selected_hour_band,
    selected_week=selected_week,
    selected_experiment_group=selected_experiment_group
)

filtered_orders = filtered_dashboard["orders"]


# ---------------------------------------------------------
# FILTERED KPI SUMMARY
# ---------------------------------------------------------

st.header("Filtered Business KPIs")

st.caption(
    f"Filters: City = {selected_city} | "
    f"Hour Band = {selected_hour_band} | "
    f"Week = {selected_week} | "
    f"Experiment Group = {selected_experiment_group}"
)

kpi1, kpi2, kpi3 = st.columns(3)

with kpi1:
    st.metric("Delivered Orders", f"{filtered_dashboard['total_orders']:,}")
    st.caption("Count of delivered orders matching the selected filters.")

with kpi2:
    st.metric("GMV", f"₹{filtered_dashboard['total_gmv']:,.2f}")
    st.caption("Total gross merchandise value before discounts and fees.")

with kpi3:
    st.metric("Average Order Value", f"₹{filtered_dashboard['aov']:,.2f}")
    st.caption("GMV divided by the number of delivered orders.")

kpi4, kpi5, kpi6 = st.columns(3)

with kpi4:
    st.metric("Variable CM / Order", f"₹{filtered_dashboard['cm_per_order']:,.2f}")
    st.caption(
        "Net revenue minus rider and ₹7 packaging costs, per order. "
        "Excludes fixed night-store costs."
    )

with kpi5:
    st.metric("Repeat Customer Rate", f"{filtered_dashboard['repeat_rate']:.2f}%")
    st.caption(
        "Customers with more than one order ÷ active customers "
        "within the selected filters."
    )

with kpi6:
    st.metric("On-Time Delivery", f"{filtered_dashboard['on_time_rate']:.2f}%")
    st.caption(
        "Orders delivered within the promised time ÷ orders with "
        "valid promised and delivered times."
    )

st.divider()

# ---------------------------------------------------------
# ORDER-LEVEL DRILL-DOWN
# ---------------------------------------------------------


with st.expander("Explore Filtered Orders", expanded=False):

    st.write(
        f"{len(filtered_orders):,} delivered orders match your selected filters."
    )

    drilldown_columns = [
        "order_id",
        "customer_id",
        "city",
        "order_date",
        "order_hour",
        "week_number",
        "experiment_group",
        "gmv",
        "discount",
        "delivery_fee",
        "variable_cm",
        "promised_minutes",
        "delivered_minutes"
    ]

    # Search by order ID or customer ID.
    search_term = st.text_input(
        "Search Order ID or Customer ID",
        placeholder="Enter an order ID or customer ID"
    )

    drilldown_view = filtered_orders.copy()

    if search_term.strip():
        search_term = search_term.strip()

        matching_rows = (
            drilldown_view["order_id"].astype(str).str.contains(
                search_term, case=False, na=False
            )
            |
            drilldown_view["customer_id"].astype(str).str.contains(
                search_term, case=False, na=False
            )
        )

        drilldown_view = drilldown_view[matching_rows]

    st.caption(f"Matching records: {len(drilldown_view):,}")

    # Download all matching filtered records.
    st.download_button(
        label="Download Filtered Orders CSV",
        data=drilldown_view[drilldown_columns].to_csv(index=False),
        file_name="zippto_filtered_orders.csv",
        mime="text/csv"
    )

    # Limit displayed rows to keep the dashboard responsive.
    display_limit = st.selectbox(
        "Rows to display",
        [100, 250, 500, 1000],
        index=1
    )

    display_data = (
        drilldown_view[drilldown_columns]
        .sort_values("order_date", ascending=False)
        .head(display_limit)
    )

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "order_id": st.column_config.TextColumn("Order ID"),
            "customer_id": st.column_config.TextColumn("Customer ID"),
            "city": st.column_config.TextColumn("City"),
            "order_date": st.column_config.DateColumn("Order Date"),
            "order_hour": st.column_config.NumberColumn("Hour", format="%d"),
            "week_number": st.column_config.NumberColumn("Week", format="%d"),
            "experiment_group": st.column_config.TextColumn("Experiment Group"),
            "gmv": st.column_config.NumberColumn("GMV (₹)", format="₹%.2f"),
            "discount": st.column_config.NumberColumn("Discount (₹)", format="₹%.2f"),
            "delivery_fee": st.column_config.NumberColumn("Delivery Fee (₹)", format="₹%.2f"),
            "variable_cm": st.column_config.NumberColumn("Variable CM (₹)", format="₹%.2f"),
            "promised_minutes": st.column_config.NumberColumn("Promised (min)", format="%d"),
            "delivered_minutes": st.column_config.NumberColumn("Delivered (min)", format="%d")
        }
    )




# Create dashboard navigation tabs.
overview_tab, economics_tab, experiment_tab = st.tabs(
    ["Business Overview", "Unit Economics", "Experiment Analysis"]
)


# ---------------------------------------------------------
# TAB 1: BUSINESS OVERVIEW
# ---------------------------------------------------------
with overview_tab:

    st.header("Business Performance Since Launch")

    
    # Display filter-responsive business KPIs.
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Delivered Orders",
        f"{filtered_dashboard['total_orders']:,}"
    )

    col2.metric(
        "Night Order Share",
        f"{filtered_dashboard['night_share']:.2f}%"
    )

    col3.metric(
        "Night Orders",
        f"{filtered_dashboard['night_orders']:,}"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Day AOV",
        f"₹{filtered_dashboard['day_aov']:,.2f}"
    )

    col5.metric(
        "Night AOV",
        f"₹{filtered_dashboard['night_aov']:,.2f}"
    )

    col6.metric(
        "Night Refund Rate",
        f"{filtered_dashboard['night_refund_rate']:.2f}%"
    )

    st.divider()



    # Compare filtered day and night variable contribution margin.
    st.subheader("Filtered Day vs Night Contribution Margin")

    period_orders = filtered_orders.copy()

    period_orders["period"] = period_orders["order_hour"].apply(
        lambda hour: "Night" if 0 <= hour <= 3 else "Day"
    )

    period_summary = (
        period_orders.groupby("period")
        .agg(
            delivered_orders=("order_id", "count"),
            total_variable_cm=("variable_cm", "sum")
        )
        .reset_index()
    )

    period_summary["cm_per_order"] = (
        period_summary["total_variable_cm"]
        / period_summary["delivered_orders"]
    )

    if not period_summary.empty:

        figure = px.bar(
            period_summary,
            x="period",
            y="cm_per_order",
            color="period",
            text_auto=".2f",
            title="Filtered Variable CM per Order",
            labels={
                "period": "Operating Period",
                "cm_per_order": "Variable CM per Order (₹)"
            }
        )

        figure.add_hline(y=0, line_dash="dash", line_color="gray")

        figure.update_layout(
            yaxis=dict(title="Variable CM per Order", tickprefix="₹"),
            showlegend=False
        )

        st.plotly_chart(figure, use_container_width=True)

    else:
        st.info("No orders match the selected filters.")

    st.caption(
        "This filtered chart shows variable contribution margin and excludes "
        "fixed night-store costs."
    )


    # Full-period business takeaway.
    st.info(
        "Night orders account for 16.89% of delivered orders since launch, "
        "but night contribution margin is negative at approximately ₹21.52 "
        "per order. Day operations generate approximately ₹97.17 per order. "
        "These are full-period fully loaded contribution margin figures."
    )

    # Filter-responsive refund rate comparison.
    st.subheader("Filtered Refund Rate Comparison")

    refund_chart = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Refund Rate (%)": [
            filtered_dashboard["day_refund_rate"],
            filtered_dashboard["night_refund_rate"]
        ]
    })

    figure = px.bar(
        refund_chart,
        x="Period",
        y="Refund Rate (%)",
        color="Period",
        text_auto=".2f",
        title="Refunded GMV as a Percentage of Original Order GMV"
    )

    figure.update_layout(
        yaxis_title="Refund Rate",
        yaxis_ticksuffix="%",
        showlegend=False
    )

    st.plotly_chart(figure, use_container_width=True)

    st.caption(
        "Refunds are matched to their original delivered orders and "
        "classified by the original order's operating period. "
        "Rates are calculated using refunded GMV divided by original GMV."
    )



# ---------------------------------------------------------
# TAB 2: UNIT ECONOMICS
# ---------------------------------------------------------
with economics_tab:

    st.header("Unit Economics")

    # ---------------------------------------------------------
    # CITY-WISE VARIABLE CONTRIBUTION MARGIN
    # ---------------------------------------------------------

    st.subheader("Filtered City-wise Variable CM per Order")

    city_data = filtered_orders.copy()

    city_summary = (
        city_data.groupby("city")
        .agg(
            delivered_orders=("order_id", "count"),
            variable_cm=("variable_cm", "sum")
        )
        .reset_index()
    )

    city_summary["cm_per_order"] = (
        city_summary["variable_cm"]
        / city_summary["delivered_orders"]
    )

    city_summary = city_summary.sort_values("cm_per_order")

    if not city_summary.empty:

        figure = px.bar(
            city_summary,
            x="city",
            y="cm_per_order",
            color="cm_per_order",
            text_auto=".2f",
            title="Filtered Variable CM per Order by City",
            labels={
                "city": "City",
                "cm_per_order": "Variable CM per Order (₹)"
            },
            color_continuous_midpoint=0
        )

        figure.add_hline(y=0, line_dash="dash", line_color="gray")

        figure.update_layout(
            yaxis=dict(title="Variable CM per Order", tickprefix="₹"),
            xaxis_title="City"
        )

        st.plotly_chart(figure, use_container_width=True)

        st.subheader("Filtered City-level Profitability Details")

        city_display = city_summary.rename(columns={
            "city": "City",
            "delivered_orders": "Delivered Orders",
            "variable_cm": "Variable CM (₹)",
            "cm_per_order": "Variable CM per Order (₹)"
        })

        st.dataframe(
            city_display,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Delivered Orders": st.column_config.NumberColumn(format="%d"),
                "Variable CM (₹)": st.column_config.NumberColumn(format="₹%.2f"),
                "Variable CM per Order (₹)": st.column_config.NumberColumn(format="₹%.2f")
            }
        )

    else:
        st.info("No orders match the selected filters.")

    st.caption(
        "City-level analysis follows the selected global filters "
        "and excludes fixed store costs."
    )

    st.divider()

    # ---------------------------------------------------------
    # HOURLY VARIABLE CONTRIBUTION MARGIN
    # ---------------------------------------------------------

    st.subheader("Filtered Hourly Contribution Margin")

    hourly_filtered = filtered_orders.copy()

    hourly_summary = (
        hourly_filtered.groupby("order_hour")
        .agg(
            delivered_orders=("order_id", "count"),
            total_variable_cm=("variable_cm", "sum")
        )
        .reset_index()
        .sort_values("order_hour")
    )

    hourly_summary["variable_cm_per_order"] = (
        hourly_summary["total_variable_cm"]
        / hourly_summary["delivered_orders"]
    )

    if not hourly_summary.empty:

        hourly_summary["hour_label"] = (
            hourly_summary["order_hour"].astype(int).astype(str).str.zfill(2)
            + ":00"
        )

        figure = px.line(
            hourly_summary,
            x="hour_label",
            y="variable_cm_per_order",
            markers=True,
            text="variable_cm_per_order",
            title="Filtered Variable CM per Order by Hour",
            labels={
                "hour_label": "Hour of Day",
                "variable_cm_per_order": "Variable CM per Order (₹)"
            }
        )

        figure.add_hline(y=0, line_dash="dash", line_color="gray")

        figure.update_traces(
            texttemplate="%{text:.2f}",
            textposition="top center"
        )

        figure.update_layout(
            xaxis_title="Hour of Day",
            yaxis=dict(
                title="Variable CM per Order (₹)",
                tickprefix="₹"
            ),
            showlegend=False
        )

        st.plotly_chart(figure, use_container_width=True)

    else:
        st.info("No hourly data matches the selected filters.")

    st.caption(
        "Hourly analysis follows the selected global filters "
        "and excludes fixed store costs."
    )


# ---------------------------------------------------------
# TAB 3: EXPERIMENT ANALYSIS
# ---------------------------------------------------------

with experiment_tab:

    st.header("Free Delivery Experiment")

    st.write(
        "Comparison of customers randomly assigned to Control "
        "and Free Delivery groups."
    )

    st.info(
        "Experiment results use the full randomized customer population. "
        "Global dashboard filters do not alter these results, preserving "
        "the original experiment comparison."
    )

    # ---------------------------------------------------------
    # EXPERIMENT GROUP DATA
    # ---------------------------------------------------------

    control_data = experiment_metrics[
        experiment_metrics["experiment_group"] == "control"
    ]

    treatment_data = experiment_metrics[
        experiment_metrics["experiment_group"] == "free_delivery"
    ]

    if control_data.empty or treatment_data.empty:
        st.error("Expected experiment groups were not found in the dataset.")
        st.stop()

    control = control_data.iloc[0]
    treatment = treatment_data.iloc[0]

    # Calculate treatment effects directly from the data.
    order_lift = (
        treatment["orders_per_user"] / control["orders_per_user"] - 1
    ) * 100

    conversion_difference = (
        treatment["conversion_rate"] - control["conversion_rate"]
    )

    cm_change = treatment["cm_per_user"] - control["cm_per_user"]

    # ---------------------------------------------------------
    # MAIN EXPERIMENT KPIs
    # ---------------------------------------------------------

    st.subheader("Experiment Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Control Orders / User",
        f"{control['orders_per_user']:.4f}"
    )

    col2.metric(
        "Free Delivery Orders / User",
        f"{treatment['orders_per_user']:.4f}",
        f"{order_lift:+.2f}%"
    )

    col3.metric(
        "Treatment CM / User",
        f"₹{treatment['cm_per_user']:.2f}",
        f"₹{cm_change:+.2f}",
        delta_color="inverse"
    )

    st.divider()

    # ---------------------------------------------------------
    # CUSTOMER CONVERSION
    # ---------------------------------------------------------

    st.subheader("Customer Conversion")

    conversion_chart = pd.DataFrame({
        "Group": ["Control", "Free Delivery"],
        "Conversion Rate (%)": [
            control["conversion_rate"],
            treatment["conversion_rate"]
        ]
    })

    figure = px.bar(
        conversion_chart,
        x="Group",
        y="Conversion Rate (%)",
        color="Group",
        text_auto=".2f",
        title="Percentage of Assigned Customers Who Ordered",
        labels={
            "Conversion Rate (%)": "Conversion Rate (%)"
        }
    )

    figure.update_layout(
        yaxis_title="Conversion Rate",
        yaxis_ticksuffix="%",
        showlegend=False
    )

    st.plotly_chart(figure, use_container_width=True)

    st.caption(
        f"Conversion difference: {conversion_difference:+.2f} "
        "percentage points. This difference was not statistically "
        "significant (p = 0.3773)."
    )

    # ---------------------------------------------------------
    # CONTRIBUTION MARGIN PER ASSIGNED CUSTOMER
    # ---------------------------------------------------------

    st.subheader("Contribution Margin per Assigned Customer")

    cm_user_chart = pd.DataFrame({
        "Group": ["Control", "Free Delivery"],
        "CM per User (₹)": [
            control["cm_per_user"],
            treatment["cm_per_user"]
        ]
    })

    figure = px.bar(
        cm_user_chart,
        x="Group",
        y="CM per User (₹)",
        color="Group",
        text_auto=".2f",
        title="Variable Contribution Margin per Assigned Customer",
        labels={
            "CM per User (₹)": "CM per Assigned Customer (₹)"
        }
    )

    figure.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    figure.update_layout(
        yaxis=dict(
            title="CM per Assigned Customer",
            tickprefix="₹"
        ),
        showlegend=False
    )

    st.plotly_chart(figure, use_container_width=True)

    st.caption(
        f"Free delivery changed contribution margin by ₹{cm_change:.2f} "
        "per assigned customer."
    )

    st.divider()

    # ---------------------------------------------------------
    # WEEKLY EXPERIMENT TRENDS
    # ---------------------------------------------------------

    st.subheader("Weekly Experiment Trends")

    weekly_chart_data = weekly_summary.sort_values(
        "week_number"
    ).copy()

    # Weekly order frequency.
    figure = px.line(
        weekly_chart_data,
        x="week_number",
        y="orders_per_user",
        color="experiment_group",
        markers=True,
        title="Weekly Orders per Assigned Customer",
        labels={
            "week_number": "Experiment Week",
            "orders_per_user": "Orders per User",
            "experiment_group": "Experiment Group"
        }
    )

    figure.update_xaxes(
        dtick=1,
        title="Experiment Week"
    )

    figure.update_layout(
        yaxis_title="Orders per Assigned Customer",
        legend_title_text="Experiment Group"
    )

    st.plotly_chart(figure, use_container_width=True)

    # Weekly contribution margin.
    figure = px.line(
        weekly_chart_data,
        x="week_number",
        y="cm_per_user",
        color="experiment_group",
        markers=True,
        title="Weekly Contribution Margin per Assigned Customer",
        labels={
            "week_number": "Experiment Week",
            "cm_per_user": "CM per User (₹)",
            "experiment_group": "Experiment Group"
        }
    )

    figure.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    figure.update_xaxes(
        dtick=1,
        title="Experiment Week"
    )

    figure.update_layout(
        yaxis=dict(
            title="CM per Assigned Customer",
            tickprefix="₹"
        ),
        legend_title_text="Experiment Group"
    )

    st.plotly_chart(figure, use_container_width=True)

    # ---------------------------------------------------------
    # WEEKLY STATISTICAL TESTS
    # ---------------------------------------------------------

    st.subheader("Weekly Order Frequency Statistical Tests")

    weekly_test_display = (
        weekly_tests.sort_values("week_number")
        [[
            "week_number",
            "control_orders_per_user",
            "treatment_orders_per_user",
            "absolute_effect",
            "relative_lift_pct",
            "ci_lower",
            "ci_upper",
            "p_value"
        ]]
        .rename(columns={
            "week_number": "Week",
            "control_orders_per_user": "Control Orders / User",
            "treatment_orders_per_user": "Free Delivery Orders / User",
            "absolute_effect": "Absolute Effect",
            "relative_lift_pct": "Relative Lift (%)",
            "ci_lower": "95% CI Lower",
            "ci_upper": "95% CI Upper",
            "p_value": "P-value"
        })
    )

    st.dataframe(
        weekly_test_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Week": st.column_config.NumberColumn(format="%d"),
            "Control Orders / User": st.column_config.NumberColumn(format="%.4f"),
            "Free Delivery Orders / User": st.column_config.NumberColumn(format="%.4f"),
            "Absolute Effect": st.column_config.NumberColumn(format="%.4f"),
            "Relative Lift (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "95% CI Lower": st.column_config.NumberColumn(format="%.4f"),
            "95% CI Upper": st.column_config.NumberColumn(format="%.4f"),
            "P-value": st.column_config.NumberColumn(format="%.5f")
        }
    )

    st.caption(
        "P-values shown are unadjusted weekly Welch test results. "
        "Confidence intervals represent the difference in orders "
        "per assigned customer between the two groups."
    )

    st.info(
        "The order-frequency lift weakened over the eight weeks. "
        "The treatment group generated lower contribution margin "
        "per assigned customer in every observed week."
    )

    st.divider()

    # ---------------------------------------------------------
    # EXPERIMENT PERFORMANCE SUMMARY TABLE
    # ---------------------------------------------------------

    st.subheader("Experiment Performance Summary")

    display_metrics = experiment_metrics[
        [
            "experiment_group",
            "assigned_users",
            "night_orders",
            "conversion_rate",
            "orders_per_user",
            "aov",
            "revenue_per_user",
            "cm_per_user"
        ]
    ].copy()

    display_metrics["experiment_group"] = (
        display_metrics["experiment_group"].replace({
            "control": "Control",
            "free_delivery": "Free Delivery"
        })
    )

    st.dataframe(
        display_metrics,
        use_container_width=True,
        hide_index=True,
        column_config={
            "experiment_group": st.column_config.TextColumn(
                "Experiment Group"
            ),
            "assigned_users": st.column_config.NumberColumn(
                "Assigned Users",
                format="%d"
            ),
            "night_orders": st.column_config.NumberColumn(
                "Night Orders",
                format="%d"
            ),
            "conversion_rate": st.column_config.NumberColumn(
                "Conversion Rate (%)",
                format="%.2f%%"
            ),
            "orders_per_user": st.column_config.NumberColumn(
                "Orders / User",
                format="%.4f"
            ),
            "aov": st.column_config.NumberColumn(
                "AOV (₹)",
                format="₹%.2f"
            ),
            "revenue_per_user": st.column_config.NumberColumn(
                "Revenue / User (₹)",
                format="₹%.2f"
            ),
            "cm_per_user": st.column_config.NumberColumn(
                "CM / User (₹)",
                format="₹%.2f"
            )
        }
    )

    st.divider()

    # ---------------------------------------------------------
    # STATISTICAL FINDINGS
    # ---------------------------------------------------------

    st.subheader("Statistical Findings")

    st.markdown("""
    - **Randomization:** No significant deviation from a 50/50 assignment
      (p = 0.3389).
    - **Conversion:** Increased by 0.35 percentage points, but the result
      was not statistically significant (p = 0.3773).
    - **Order frequency:** Increased by approximately 14.86%.
      The 95% confidence interval for the absolute effect was
      0.0670 to 0.1262 orders per assigned customer.
    - **Contribution margin:** Decreased by approximately ₹12.48 per
      assigned customer. The 95% confidence interval was approximately
      -₹14.16 to -₹10.80.
    - **Adjusted analysis:** The order-frequency increase and CM decline
      remained statistically significant after adjusting for customer
      tenure and city.
    """)

    st.subheader("Business Recommendation")

    st.error(
        "Do not roll out blanket free delivery. The offer increased "
        "order frequency but reduced contribution margin. "
        "Test targeted incentives or minimum-order thresholds."
    )

    st.caption(
        "Experiment contribution margin is variable CM and excludes shared "
        "fixed night-store costs. Statistical results are from Notebook 03."
    )

# Display the data period and dashboard note.
st.divider()
st.caption(
    "Zippto Analytics | Built using cleaned project datasets | "
    "All financial values are in INR (₹)."
)