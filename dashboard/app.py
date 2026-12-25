# Build the Zippto Night Delivery dashboard using Streamlit and Plotly.
import streamlit as st
import pandas as pd
import plotly.express as px
from utils import load_data, calculate_overview, calculate_experiment_metrics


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
    st.plotly_chart(figure, use_container_width=True)

    # Display the city profitability table.
    st.subheader("City-level Profitability Details")

    st.dataframe(
        night_city[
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
        }).round(2),
        use_container_width=True,
        hide_index=True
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
    st.plotly_chart(figure, use_container_width=True)

    st.caption(
        "Important: Fixed night-store costs are allocated equally across "
        "the four night hours for this hourly view. This is a reporting "
        "assumption, not the actual cost incurred independently in each hour."
    )

    # Display the overall day and night profitability table.
    st.subheader("Day vs Night Profitability")

    st.dataframe(
        day_night.round(2),
        use_container_width=True,
        hide_index=True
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

    col3.metric(
        "CM per User",
        f"₹{treatment['cm_per_user']:.2f}",
        f"₹{treatment['cm_per_user'] - control['cm_per_user']:.2f}"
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
        weekly_test_display.round(5),
        use_container_width=True,
        hide_index=True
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
        display_metrics.round(2),
        use_container_width=True,
        hide_index=True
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

    st.error(
        "Business recommendation: Do not roll out blanket free delivery. "
        "The offer increased order frequency but reduced contribution "
        "margin. Test targeted incentives or minimum-order thresholds."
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