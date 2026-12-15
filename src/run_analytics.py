
import sqlite3
import pandas as pd

db = sqlite3.connect("output/crm_warehouse.db")

queries = {
    "1. Leads by Lifecycle Stage": """
        SELECT lifecycle_stage, COUNT(*) AS total_leads
        FROM leads
        GROUP BY lifecycle_stage
        ORDER BY total_leads DESC
    """,

    "2. Team Workload": """
        SELECT team, priority, COUNT(*) AS lead_count
        FROM leads
        GROUP BY team, priority
        ORDER BY team, priority
    """,

    "3. Renewal Window Value": """
        SELECT SUM(amount) AS renewal_window_value
        FROM orders
        WHERE date(contract_end_date)
        BETWEEN date('2026-11-16')
        AND date('2026-11-16', '+90 days')
    """,

    "4. Best Lead Source": """
        SELECT
            source,
            COUNT(*) AS total_leads,
            SUM(CASE
                WHEN lifecycle_stage IN
                ('SQL', 'Opportunity', 'Customer - Active',
                 'Customer - Onboarding', 'Renewal', 'Win-back')
                THEN 1 ELSE 0
            END) AS qualified_leads,
            ROUND(100.0 * SUM(CASE
                WHEN lifecycle_stage IN
                ('SQL', 'Opportunity', 'Customer - Active',
                 'Customer - Onboarding', 'Renewal', 'Win-back')
                THEN 1 ELSE 0
            END) / COUNT(*), 2) AS qualified_percentage
        FROM leads
        GROUP BY source
        ORDER BY qualified_percentage DESC
    """,

    "5. High Severity Open Tickets": """
        SELECT
            l.lead_id,
            l.first_name,
            l.last_name,
            t.ticket_id,
            t.severity,
            t.status,
            COALESCE(SUM(o.amount), 0) AS customer_value
        FROM tickets t
        JOIN leads l ON t.lead_id = l.lead_id
        LEFT JOIN orders o ON l.lead_id = o.lead_id
        WHERE t.severity = 'High'
        AND t.status IN ('Open', 'Pending', 'Escalated')
        GROUP BY l.lead_id, l.first_name, l.last_name,
                 t.ticket_id, t.severity, t.status
        ORDER BY customer_value DESC
    """
}

with open("output/analytics_results.txt", "w", encoding="utf-8") as file:

    for title, query in queries.items():

        result = pd.read_sql_query(query, db)

        print("\n", title)
        print(result.to_string(index=False))

        file.write("\n" + title + "\n")
        file.write(result.to_string(index=False))
        file.write("\n\n")

db.close()

print("\nAll analytics results saved successfully!")
