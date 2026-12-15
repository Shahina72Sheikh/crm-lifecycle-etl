
import pandas as pd
import sqlite3
import os
import re

TODAY = pd.Timestamp("2026-11-16")

os.makedirs("output/queues", exist_ok=True)

rejects = []


def read_file(name):
    return pd.read_csv(
        "data/raw/" + name + ".csv",
        dtype=str,
        keep_default_na=False
    )


def clean_date(value):
    if not value or str(value).strip() == "":
        return pd.NaT

    return pd.to_datetime(
        value,
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )


def clean_amount(value):
    value = str(value).strip()
    value = re.sub(r"[^0-9.\-]", "", value)

    try:
        return float(value)
    except:
        return None


def add_reject(row, reason):
    record = row.to_dict()
    record["reject_reason"] = reason
    rejects.append(record)


# -------------------------------
# 1. EXTRACT
# -------------------------------

leads = read_file("leads")
activities = read_file("activities")
opportunities = read_file("opportunities")
orders = read_file("orders")
tickets = read_file("tickets")

print("RAW RECORD COUNTS")
print("Leads:", len(leads))
print("Activities:", len(activities))
print("Opportunities:", len(opportunities))
print("Orders:", len(orders))
print("Tickets:", len(tickets))


# -------------------------------
# 2. CLEAN LEADS
# -------------------------------

leads["email"] = leads["email"].str.strip().str.lower()

leads["created_date"] = leads["created_date"].apply(clean_date)

leads["company_size"] = pd.to_numeric(
    leads["company_size"], errors="coerce"
)

leads["first_name"] = leads["first_name"].str.strip().str.title()
leads["last_name"] = leads["last_name"].str.strip().str.title()

leads["country"] = leads["country"].str.strip().str.upper()

country_map = {
    "US": "USA",
    "UNITED STATES": "USA",
    "IN": "INDIA",
    "UK": "UNITED KINGDOM",
    "DE": "GERMANY"
}

leads["country"] = leads["country"].replace(country_map)

leads["lead_status"] = leads["lead_status"].str.strip().str.title()

email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

valid = (
    leads["email"].str.match(email_pattern, na=False)
    & leads["created_date"].notna()
)

for _, row in leads[~valid].iterrows():
    reason = "Missing or invalid email"

    if pd.notna(row["created_date"]) is False:
        reason = "Invalid created date"

    add_reject(row, reason)

clean_leads = leads[valid].copy()

# Map duplicate email records to one canonical lead
clean_leads = clean_leads.sort_values(
    ["created_date", "lead_id"]
)

lead_map = {}

for _, row in clean_leads.iterrows():
    email = row["email"]

    if email not in lead_map:
        lead_map[email] = row["lead_id"]

email_to_id = lead_map.copy()

lead_id_map = {}

for _, row in leads.iterrows():
    if row["email"] in email_to_id:
        lead_id_map[row["lead_id"]] = email_to_id[row["email"]]

clean_leads["canonical_id"] = clean_leads["email"].map(email_to_id)

clean_leads = clean_leads.drop_duplicates(
    subset="email",
    keep="first"
)

clean_leads["lead_id"] = clean_leads["canonical_id"]

clean_leads = clean_leads.drop(columns=["canonical_id"])

print("CLEAN LEADS:", len(clean_leads))


# -------------------------------
# 3. CLEAN CHILD DATA
# -------------------------------

def prepare_child(data, id_column, date_column, name):

    data = data.drop_duplicates(
        subset=id_column,
        keep="first"
    ).copy()

    data["lead_id"] = data["lead_id"].map(lead_id_map)

    data[date_column] = data[date_column].apply(clean_date)

    valid = (
        data["lead_id"].notna()
        & data[date_column].notna()
    )

    if name == "activities":
        valid = valid & (data[date_column] <= TODAY)

    for _, row in data[~valid].iterrows():
        add_reject(row, "Invalid date or unmatched lead")

    return data[valid].copy()


activities = prepare_child(
    activities, "activity_id", "activity_date", "activities"
)

opportunities = prepare_child(
    opportunities, "opp_id", "close_date", "opportunities"
)

orders = prepare_child(
    orders, "order_id", "order_date", "orders"
)

orders["contract_end_date"] = orders["contract_end_date"].apply(clean_date)

orders["contract_end_date"] = orders["contract_end_date"].dt.strftime("%Y-%m-%d")

tickets = prepare_child(
    tickets, "ticket_id", "opened_date", "tickets"
)


# Clean amounts
opportunities["amount"] = opportunities["amount"].apply(clean_amount)
orders["amount"] = orders["amount"].apply(clean_amount)

# Reject invalid amounts
for data, column in [
    (opportunities, "amount"),
    (orders, "amount")
]:
    invalid = data[column].isna()

    for _, row in data[invalid].iterrows():
        add_reject(row, "Invalid amount")

    data.drop(index=data[invalid].index, inplace=True)


# Normalize activity types and ticket fields
activities["activity_type"] = activities["activity_type"].str.strip().str.lower()

tickets["status"] = tickets["status"].str.strip().str.title()
tickets["severity"] = tickets["severity"].str.strip().str.title()

opportunities["stage"] = opportunities["stage"].str.strip().str.title()


# -------------------------------
# 4. LEAD SCORING
# -------------------------------

weights = {
    "web_visit": 3,
    "email_open": 1,
    "form_submit": 8,
    "call": 10,
    "meeting": 15,
    "demo_request": 20
}

activities["score"] = activities["activity_type"].map(weights).fillna(0)

scores = activities.groupby("lead_id")["score"].sum()

clean_leads["lead_score"] = (
    clean_leads["lead_id"].map(scores).fillna(0).clip(upper=100)
)


# -------------------------------
# 5. LIFECYCLE AND ROUTING
# -------------------------------

def route_lead(row):

    lead_id = row["lead_id"]
    score = row["lead_score"]
    status = row["lead_status"]

    customer_orders = orders[orders["lead_id"] == lead_id]

    customer_tickets = tickets[
        (tickets["lead_id"] == lead_id)
        & (tickets["status"] != "Closed")
    ]

    customer_opps = opportunities[
        (opportunities["lead_id"] == lead_id)
        & (~opportunities["stage"].isin(["Closed Won", "Closed Lost"]))
    ]

    # High severity support takes priority
    if (
        not customer_tickets.empty
        and (customer_tickets["severity"] == "High").any()
    ):
        return "Customer - Service", "Service", "High", "High severity open ticket"

    if not customer_orders.empty:

        end_dates = orders.loc[
            orders["lead_id"] == lead_id,
            "contract_end_date"
        ] if "contract_end_date" in orders.columns else pd.Series(dtype=object)

        if "contract_end_date" in orders.columns:
            end_dates = end_dates.apply(clean_date)
            end_dates = end_dates.dropna()

            if not end_dates.empty:
                latest_end = end_dates.max()

                if latest_end < TODAY:
                    return "Win-back", "Win-back", "High", "Contract expired"

                if latest_end <= TODAY + pd.Timedelta(days=90):
                    return "Renewal", "Renewals", "High", "Contract ending within 90 days"

        recent_orders = orders[
            (orders["lead_id"] == lead_id)
            & (orders["order_date"] >= TODAY - pd.Timedelta(days=30))
        ]

        if not recent_orders.empty:
            return "Customer - Onboarding", "Customer Success (Onboarding)", "High", "Recently purchased"

        return "Customer - Active", "Account Management", "Medium", "Existing customer"

    if not customer_opps.empty:
        company_size = row["company_size"]

        if company_size >= 500:
            return "Opportunity", "Enterprise Sales", "High", "Open enterprise opportunity"

        return "Opportunity", "Inside Sales", "High", "Open sales opportunity"

    if status == "Lost":
        return "Lost", "Win-back", "Medium", "Previously lost lead"

    if status == "Disqualified":
        return "Disqualified", "Marketing Nurture", "Low", "Disqualified lead"

    if score >= 60 or status == "Qualified":
        if row["company_size"] >= 500:
            return "SQL", "Enterprise Sales", "High", "High score or qualified enterprise lead"

        return "SQL", "Inside Sales", "High", "High score or qualified lead"

    if score >= 30:
        return "MQL", "Inside Sales", "Medium", "Lead engagement score reached 30"

    last_activity = activities[
        activities["lead_id"] == lead_id
    ]["activity_date"]

    if (
        last_activity.empty
        and (TODAY - row["created_date"]).days > 90
    ):
        return "Dormant", "Reactivation", "Low", "No activity for over 90 days"

    if (
        not last_activity.empty
        and (TODAY - last_activity.max()).days > 90
    ):
        return "Dormant", "Reactivation", "Low", "No recent activity for over 90 days"

    if status == "New":
        return "Subscriber", "Marketing Nurture", "Low", "New lead"

    return "Nurture", "Marketing Nurture", "Low", "Lead needs further engagement"


routes = clean_leads.apply(route_lead, axis=1, result_type="expand")

clean_leads[["lifecycle_stage", "team", "priority", "reason"]] = routes


# -------------------------------
# 6. LOAD INTO SQLITE
# -------------------------------

os.makedirs("output", exist_ok=True)

connection = sqlite3.connect("output/crm_warehouse.db")

clean_leads.to_sql(
    "leads", connection, if_exists="replace", index=False
)

activities.to_sql(
    "activities", connection, if_exists="replace", index=False
)

opportunities.to_sql(
    "opportunities", connection, if_exists="replace", index=False
)

orders.to_sql(
    "orders", connection, if_exists="replace", index=False
)

tickets.to_sql(
    "tickets", connection, if_exists="replace", index=False
)

print("\nDATABASE LOADED SUCCESSFULLY")


# -------------------------------
# 7. TEAM WORK QUEUES
# -------------------------------

for team in clean_leads["team"].unique():

    queue = clean_leads[
        clean_leads["team"] == team
    ]

    filename = team.lower().replace(" ", "_") + ".csv"

    queue.to_csv(
        "output/queues/" + filename,
        index=False
    )

    print("Queue created:", filename)


# -------------------------------
# 8. REJECTS FILE
# -------------------------------

if rejects:
    pd.DataFrame(rejects).to_csv(
        "output/rejects.csv",
        index=False
    )
else:
    pd.DataFrame(
        columns=["reject_reason"]
    ).to_csv("output/rejects.csv", index=False)


# -------------------------------
# 9. LOG COUNTS
# -------------------------------

print("\nFINAL ROW COUNTS")
print("Clean leads:", len(clean_leads))
print("Activities:", len(activities))
print("Opportunities:", len(opportunities))
print("Orders:", len(orders))
print("Tickets:", len(tickets))
print("Rejected records:", len(rejects))

connection.close()

print("\nETL PIPELINE COMPLETED SUCCESSFULLY!")

