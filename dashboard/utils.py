
# Load dashboard datasets and calculate reusable business and experiment metrics.
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_PATH = PROJECT_ROOT / "data" / "cleaned"

LAUNCH_DATE = "2026-09-28"



def load_data():
    # Load all eight exported datasets.
    filenames = {
        "orders": "orders_business_cleaned.csv",
        "hourly": "hourly_profitability.csv",
        "day_night": "day_night_profitability.csv",
        "city": "city_profitability.csv",
        "experiment_summary": "experiment_summary.csv",
        "experiment": "experiment_customer_level.csv",
        "weekly_summary": "weekly_experiment_summary.csv",
        "weekly_tests": "weekly_experiment_tests.csv"
    }

    data = {}

    for key, filename in filenames.items():
        filepath = CLEAN_PATH / filename

        if not filepath.exists():
            raise FileNotFoundError(f"Missing dataset: {filepath}")

        data[key] = pd.read_csv(filepath)

    return data




def calculate_overview(orders, day_night):
    # Work on a copy to avoid modifying the original dataset.
    df = orders.copy()

    df["order_date"] = pd.to_datetime(df["order_date"])

    # Delivered orders since launch.
    delivered = df[
        (df["order_date"] >= LAUNCH_DATE) &
        (df["status"].str.upper() == "DELIVERED")
    ].copy()

    # Separate day and night delivered orders.
    night_orders = delivered[delivered["is_night"] == True]
    day_orders = delivered[delivered["is_night"] == False]

    total_orders = len(delivered)

    night_aov = night_orders["gmv"].sum() / len(night_orders)
    day_aov = day_orders["gmv"].sum() / len(day_orders)

    night_share = len(night_orders) / total_orders * 100

    # Match each refund to its original delivered order.
    refunds = df[
        df["status"].str.upper() == "REFUNDED"
    ].copy()

    refunds["original_order_id"] = (
        refunds["order_id"]
        .astype(str)
        .str.replace(r"-R$", "", regex=True)
    )

    refund_totals = (
        refunds.groupby("original_order_id")["gmv"]
        .apply(lambda values: values.abs().sum())
        .reset_index(name="refunded_gmv")
    )

    delivered["original_order_id"] = (
        delivered["order_id"].astype(str)
    )

    delivered = delivered.merge(
        refund_totals,
        on="original_order_id",
        how="left",
        validate="one_to_one"
    )

    delivered["refunded_gmv"] = (
        delivered["refunded_gmv"].fillna(0)
    )

    # Calculate refund rates using the original order's period.
    night_data = delivered[delivered["is_night"] == True]
    day_data = delivered[delivered["is_night"] == False]

    night_refund_rate = (
        night_data["refunded_gmv"].sum()
        / night_data["gmv"].sum() * 100
    )

    day_refund_rate = (
        day_data["refunded_gmv"].sum()
        / day_data["gmv"].sum() * 100
    )

    night_cm = day_night.loc[
        day_night["period"] == "Night", "cm_per_order"
    ].iloc[0]

    day_cm = day_night.loc[
        day_night["period"] == "Day", "cm_per_order"
    ].iloc[0]

    return {
        "total_orders": total_orders,
        "night_orders": len(night_orders),
        "night_share": night_share,
        "night_aov": night_aov,
        "day_aov": day_aov,
        "night_cm": night_cm,
        "day_cm": day_cm,
        "night_refund_rate": night_refund_rate,
        "day_refund_rate": day_refund_rate
    }



def calculate_experiment_metrics(experiment):
    # Calculate experiment performance at the assigned-customer level.
    summary = experiment.groupby("experiment_group").agg(
        assigned_users=("customer_id", "nunique"),
        converted_users=("converted", "sum"),
        night_orders=("night_orders", "sum"),
        total_gmv=("night_gmv", "sum"),
        total_revenue=("night_revenue", "sum"),
        total_cm=("night_variable_cm", "sum")
    ).reset_index()

    summary["conversion_rate"] = (
        summary["converted_users"] / summary["assigned_users"] * 100
    )

    summary["orders_per_user"] = (
        summary["night_orders"] / summary["assigned_users"]
    )

    summary["aov"] = summary["total_gmv"] / summary["night_orders"]

    summary["revenue_per_user"] = (
        summary["total_revenue"] / summary["assigned_users"]
    )

    summary["cm_per_user"] = (
        summary["total_cm"] / summary["assigned_users"]
    )

    return summary





def calculate_filtered_dashboard(
    orders,
    experiment,
    selected_city,
    selected_hour_band,
    selected_week,
    selected_experiment_group
):
    # Work on a copy.
    df = orders.copy()

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_hour"] = pd.to_numeric(df["order_hour"])

    # -------------------------------------------------
    # MATCH REFUNDS TO THEIR ORIGINAL DELIVERED ORDERS
    # -------------------------------------------------

    refunds = df[
        df["status"].str.upper() == "REFUNDED"
    ].copy()

    refunds["original_order_id"] = (
        refunds["order_id"]
        .astype(str)
        .str.replace(r"-R$", "", regex=True)
    )

    refund_totals = (
        refunds.groupby("original_order_id")["gmv"]
        .apply(lambda values: values.abs().sum())
        .reset_index(name="refunded_gmv")
    )

    # Keep delivered orders since launch.
    df = df[
        (df["order_date"] >= pd.Timestamp(LAUNCH_DATE)) &
        (df["status"].str.upper() == "DELIVERED")
    ].copy()

    df["original_order_id"] = df["order_id"].astype(str)

    # Attach refund amounts to the original orders.
    df = df.merge(
        refund_totals,
        on="original_order_id",
        how="left",
        validate="one_to_one"
    )

    df["refunded_gmv"] = df["refunded_gmv"].fillna(0)

    # Calculate experiment week.
    df["week_number"] = (
        (df["order_date"] - pd.Timestamp(LAUNCH_DATE)).dt.days // 7
    ) + 1

    # Join experiment assignment.
    experiment_groups = experiment[
        ["customer_id", "experiment_group"]
    ].drop_duplicates()

    df = df.merge(
        experiment_groups,
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # -------------------------------------------------
    # APPLY GLOBAL FILTERS
    # -------------------------------------------------

    if selected_city != "All":
        df = df[df["city"] == selected_city]

    if selected_hour_band == "Night (00–03)":
        df = df[df["order_hour"].between(0, 3)]

    elif selected_hour_band == "Day (04–23)":
        df = df[df["order_hour"].between(4, 23)]

    if selected_experiment_group == "Control":
        df = df[df["experiment_group"].str.lower() == "control"]

    elif selected_experiment_group == "Free Delivery":
        df = df[
            df["experiment_group"].str.lower() == "free_delivery"
        ]

    if selected_week != "All":
        df = df[df["week_number"] == selected_week]

    # -------------------------------------------------
    # FILTERED BUSINESS KPIs
    # -------------------------------------------------

    total_orders = len(df)
    total_gmv = df["gmv"].sum()

    aov = (
        total_gmv / total_orders
        if total_orders else 0
    )

    # Separate filtered day and night orders.
    night_orders = df[df["order_hour"].between(0, 3)]
    day_orders = df[df["order_hour"].between(4, 23)]

    night_order_count = len(night_orders)

    night_share = (
        night_order_count / total_orders * 100
        if total_orders else 0
    )

    day_aov = (
        day_orders["gmv"].mean()
        if not day_orders.empty else 0
    )

    night_aov = (
        night_orders["gmv"].mean()
        if not night_orders.empty else 0
    )

    # Refund rates based on original order GMV.
    night_refund_rate = (
        night_orders["refunded_gmv"].sum()
        / night_orders["gmv"].sum() * 100
        if night_orders["gmv"].sum() else 0
    )

    day_refund_rate = (
        day_orders["refunded_gmv"].sum()
        / day_orders["gmv"].sum() * 100
        if day_orders["gmv"].sum() else 0
    )

    # -------------------------------------------------
    # VARIABLE CONTRIBUTION MARGIN
    # -------------------------------------------------

    rider_cost = pd.Series(34, index=df.index)

    rider_cost[df["order_hour"].between(0, 3)] = 58
    rider_cost[df["order_hour"].between(4, 5)] = 42
    rider_cost[df["order_hour"].between(22, 23)] = 42

    net_revenue = (
        0.22 * (df["gmv"] - df["discount"])
        + df["delivery_fee"]
    )

    df["variable_cm"] = net_revenue - rider_cost - 7

    total_cm = df["variable_cm"].sum()

    cm_per_order = (
        total_cm / total_orders
        if total_orders else 0
    )

    # Repeat customer rate.
    customer_orders = df.groupby("customer_id").size()

    active_customers = len(customer_orders)
    repeat_customers = (customer_orders > 1).sum()

    repeat_rate = (
        repeat_customers / active_customers * 100
        if active_customers else 0
    )

    # On-time delivery rate.
    valid_delivery_times = df.dropna(
        subset=["delivered_minutes", "promised_minutes"]
    )

    on_time_rate = (
        (
            valid_delivery_times["delivered_minutes"]
            <= valid_delivery_times["promised_minutes"]
        ).mean() * 100
        if not valid_delivery_times.empty else 0
    )

    return {
        "orders": df,
        "total_orders": total_orders,
        "total_gmv": total_gmv,
        "aov": aov,
        "cm_per_order": cm_per_order,
        "repeat_rate": repeat_rate,
        "on_time_rate": on_time_rate,
        "night_orders": night_order_count,
        "night_share": night_share,
        "day_aov": day_aov,
        "night_aov": night_aov,
        "day_refund_rate": day_refund_rate,
        "night_refund_rate": night_refund_rate
    }
