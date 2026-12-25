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

with st.expander("Explore Filtered Orders"):

    st.write(
        f"Showing {len(filtered_orders):,} delivered orders matching "
        "the selected filters."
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

    st.dataframe(
        filtered_orders[drilldown_columns].sort_values(
            "order_date",
            ascending=False
        ),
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

st.divider()



# Create dashboard navigation tabs.
overview_tab, economics_tab, experiment_tab = st.tabs(
    ["Business Overview", "Unit Economics", "Experiment Analysis"]
)


# ---------------------------------------------------------
# TAB 1: BUSINESS OVERVIEW
# ---------------------------------------------------------
with overview_tab:

    st.header("Business Performance Since Launch")

    # Display the main business KPIs.
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Delivered Orders",
        f"{overview['total_orders']:,}"
    )

    col2.metric(
        "Night Order Share",
        f"{overview['night_share']:.2f}%"
    )

    col3.metric(
        "Night Orders",
        f"{overview['night_orders']:,}"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Day AOV",
        f"₹{overview['day_aov']:,.2f}"
    )

    col5.metric(
        "Night AOV",
        f"₹{overview['night_aov']:,.2f}"
    )

    col6.metric(
        "Night Refund Rate",
        f"{overview['night_refund_rate']:.2f}%"
    )

    st.divider()

    # Compare day and night contribution margin per order.
    st.subheader("Day vs Night Contribution Margin")

    cm_chart = day_night[["period", "cm_per_order"]].copy()

    figure = px.bar(
        cm_chart,
        x="period",
        y="cm_per_order",
        color="period",
        text_auto=".2f",
        title="Contribution Margin per Order",
        labels={
            "period": "Period",
            "cm_per_order": "CM per Order (₹)"
        }
    )

    figure.add_hline(y=0, line_dash="dash", line_color="gray")
    st.plotly_chart(figure, use_container_width=True)
    figure.update_layout(
        yaxis=dict(title="Contribution Margin per Order", tickprefix="₹"),
        xaxis_title="Operating Period",
        showlegend=False
    )

    # Show the key business takeaway.
    st.info(
        "Night orders account for 16.89% of delivered orders since launch, "
        "but night contribution margin is negative at approximately ₹21.52 "
        "per order. Day operations generate approximately ₹97.17 per order."
    )

    # Compare refund rates across periods.
    st.subheader("Refund Rate Comparison")

    refund_chart = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Refund Rate (%)": [
            overview["day_refund_rate"],
            overview["night_refund_rate"]
        ]
    })

    figure = px.bar(
        refund_chart,
        x="Period",
        y="Refund Rate (%)",
        color="Period",
        text_auto=".2f",
        title="Refunded GMV as a Percentage of Delivered GMV"
    )
    figure.update_layout(
        yaxis_title="Refunded GMV (% of Delivered GMV)",
        yaxis_ticksuffix="%",
        showlegend=False
    )
    st.plotly_chart(figure, use_container_width=True)


# ---------------------------------------------------------
# TAB 2: UNIT ECONOMICS
# ---------------------------------------------------------
with economics_tab:

    st.header("Night Delivery Unit Economics")

    # Compare city-level contribution margin per order.
    st.subheader("City-wise Contribution Margin per Order")

    night_city = city[
        city["period"].str.lower() == "night"
    ].copy()

    night_city = night_city.sort_values("cm_per_order")

    figure = px.bar(
        night_city,
        x="city",
        y="cm_per_order",
        color="cm_per_order",
        text_auto=".2f",
        title="Night CM per Order by City",
        labels={
            "city": "City",
            "cm_per_order": "CM per Order (₹)"
        },
        color_continuous_midpoint=0
    )

    figure.add_hline(y=0, line_dash="dash", line_color="gray")

    figure.update_layout(
        yaxis=dict(title="Contribution Margin per Order", tickprefix="₹"),
        xaxis_title="City",
        showlegend=False
    )
    st.plotly_chart(figure, use_container_width=True)

    # Display the city profitability table.
    st.subheader("City-level Profitability Details")

    city_display = night_city[
        [
            "city",
            "delivered_orders",
            "variable_cm",
            "fixed_store_cost",
            "fully_loaded_cm",
            "cm_per_order"
        ]
    ].rename(columns={
        "city": "City",
        "delivered_orders": "Night Orders",
        "variable_cm": "Variable CM (₹)",
        "fixed_store_cost": "Fixed Store Cost (₹)",
        "fully_loaded_cm": "Fully Loaded CM (₹)",
        "cm_per_order": "CM per Order (₹)"
    })

    st.dataframe(
        city_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Night Orders": st.column_config.NumberColumn(format="%d"),
            "Variable CM (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "Fixed Store Cost (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "Fully Loaded CM (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "CM per Order (₹)": st.column_config.NumberColumn(format="₹%.2f")
        }
    )

    st.divider()

    # Compare variable and fully loaded CM across operating hours.
    st.subheader("Hourly Contribution Margin")

    hourly_chart = hourly.sort_values("order_hour").copy()

    figure = px.line(
        hourly_chart,
        x="order_hour",
        y=[
            "variable_cm_per_order",
            "fully_loaded_cm_per_order"
        ],
        markers=True,
        title="Contribution Margin per Order by Hour",
        labels={
            "order_hour": "Hour of Day",
            "value": "CM per Order (₹)",
            "variable_cm_per_order": "Variable CM",
            "fully_loaded_cm_per_order": "Fully Loaded CM"
        }
    )

    figure.add_hline(y=0, line_dash="dash", line_color="gray")

    figure.update_layout(
        xaxis=dict(
            title="Hour of Day",
            tickmode="linear",
            tick0=0,
            dtick=1,
            range=[0, 23]
        ),
        yaxis=dict(
            title="Contribution Margin per Order (₹)",
            tickprefix="₹"
        ),
        legend_title_text="Margin Type"
    )

    figure.for_each_trace(
        lambda trace: trace.update(
            name={
                "variable_cm_per_order": "Variable CM",
                "fully_loaded_cm_per_order": "Fully Loaded CM"
            }.get(trace.name, trace.name)
        )
    )

    st.plotly_chart(figure, use_container_width=True)

    st.caption(
        "Important: Fixed night-store costs are allocated equally across "
        "the four night hours for this hourly view. This is a reporting "
        "assumption, not the actual cost incurred independently in each hour."
    )

    # Display the overall day and night profitability table.
    st.subheader("Day vs Night Profitability")

    day_night_display = day_night.rename(columns={
        "period": "Operating Period",
        "delivered_orders": "Delivered Orders",
        "variable_cm": "Variable Contribution Margin (₹)",
        "fixed_store_cost": "Fixed Store Costs (₹)",
        "fully_loaded_cm": "Fully Loaded Contribution Margin (₹)",
        "cm_per_order": "Fully Loaded CM per Order (₹)"
    })

    st.dataframe(
        day_night_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Delivered Orders": st.column_config.NumberColumn(format="%d"),
            "Variable Contribution Margin (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "Fixed Store Costs (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "Fully Loaded Contribution Margin (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            "Fully Loaded CM per Order (₹)": st.column_config.NumberColumn(format="₹%.2f")
        }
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

    # Retrieve the two experiment groups.
    control = experiment_metrics[
        experiment_metrics["experiment_group"] == "control"
    ]

    treatment = experiment_metrics[
        experiment_metrics["experiment_group"] == "free_delivery"
    ]

    if control.empty or treatment.empty:
        st.error("Expected experiment groups were not found in the dataset.")
        st.stop()

    control = control.iloc[0]
    treatment = treatment.iloc[0]

    # Display the main experiment metrics.
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Control Orders / User",
        f"{control['orders_per_user']:.4f}"
    )

    col2.metric(
        "Free Delivery Orders / User",
        f"{treatment['orders_per_user']:.4f}",
        f"{(treatment['orders_per_user'] / control['orders_per_user'] - 1) * 100:.2f}%"
    )

    cm_change = treatment["cm_per_user"] - control["cm_per_user"]

    col3.metric(
        "CM per User",
        f"₹{treatment['cm_per_user']:.2f}",
        f"-₹{abs(cm_change):.2f}" if cm_change < 0 else f"+₹{cm_change:.2f}",
        delta_color="normal"
    )

    st.divider()

    # Compare conversion rates between the two groups.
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
        title="Percentage of Assigned Customers Who Ordered"
    )
    figure.update_layout(
        yaxis_title="Conversion Rate",
        yaxis_ticksuffix="%",
        showlegend=False
    )

    st.plotly_chart(figure, use_container_width=True)

    st.caption(
        "Conversion difference: +0.35 percentage points. "
        "This difference was not statistically significant (p = 0.3773)."
    )

    # Compare contribution margin per assigned customer.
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
        title="Variable Contribution Margin per Assigned Customer"
    )
    figure.update_layout(
        yaxis=dict(title="CM per Assigned Customer", tickprefix="₹"),
        showlegend=False
    )
    st.plotly_chart(figure, use_container_width=True)



    # ---------------------------------------------------------
    # WEEKLY EXPERIMENT TRENDS
    # ---------------------------------------------------------

    st.divider()
    st.subheader("Weekly Experiment Trends")

    # Sort weekly summary data by experiment week.
    weekly_chart_data = weekly_summary.sort_values("week_number").copy()

    # Compare weekly orders per assigned customer.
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

    figure.update_xaxes(dtick=1)

    figure.update_layout(
        yaxis_title="Orders per Assigned Customer",
        xaxis=dict(title="Experiment Week", dtick=1),
        legend_title_text="Experiment Group"
    )
    st.plotly_chart(figure, use_container_width=True)

    # Compare weekly contribution margin per assigned customer.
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

    figure.add_hline(y=0, line_dash="dash", line_color="gray")
    figure.update_xaxes(dtick=1)
    figure.update_layout(
        yaxis=dict(title="CM per Assigned Customer", tickprefix="₹"),
        xaxis=dict(title="Experiment Week", dtick=1),
        legend_title_text="Experiment Group"
    )
    st.plotly_chart(figure, use_container_width=True)

    # Display weekly statistical test results.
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


    # Display the experiment metrics table.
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
            "experiment_group": st.column_config.TextColumn("Experiment Group"),
            "assigned_users": st.column_config.NumberColumn("Assigned Users", format="%d"),
            "night_orders": st.column_config.NumberColumn("Night Orders", format="%d"),
            "conversion_rate": st.column_config.NumberColumn("Conversion Rate (%)", format="%.2f%%"),
            "orders_per_user": st.column_config.NumberColumn("Orders / User", format="%.4f"),
            "aov": st.column_config.NumberColumn("AOV (₹)", format="₹%.2f"),
            "revenue_per_user": st.column_config.NumberColumn("Revenue / User (₹)", format="₹%.2f"),
            "cm_per_user": st.column_config.NumberColumn("CM / User (₹)", format="₹%.2f")
        }
    )

    st.divider()

    # Present the confirmed statistical results and business conclusion.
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