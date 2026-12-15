
-- =====================================================
-- FURNISHKA CRM LIFECYCLE ETL
-- ANALYTICS QUERIES
-- Reference Date: 2026-11-16
-- =====================================================


-- 1. Leads by Lifecycle Stage

SELECT lifecycle_stage, COUNT(*) AS total_leads
FROM leads
GROUP BY lifecycle_stage
ORDER BY total_leads DESC;


-- 2. Team Workload

SELECT team, priority, COUNT(*) AS lead_count
FROM leads
GROUP BY team, priority
ORDER BY team, priority;


-- 3. Renewal Window Value

SELECT SUM(amount) AS renewal_window_value
FROM orders
WHERE date(contract_end_date)
BETWEEN date('2026-11-16')
AND date('2026-11-16', '+90 days');


-- 4. Best Lead Source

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
ORDER BY qualified_percentage DESC;


-- 5. High Severity Open Tickets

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
ORDER BY customer_value DESC;


-- =====================================================
-- ANALYTICS QUERY RESULTS
-- Reference Date: 2026-11-16
-- =====================================================

/*
1. Leads by Lifecycle Stage
      lifecycle_stage  total_leads
           Subscriber           62
                  SQL           26
                  MQL           26
          Opportunity           23
    Customer - Active           22
              Dormant           20
             Win-back           15
         Disqualified           11
Customer - Onboarding           10
              Renewal            8
                 Lost            7
   Customer - Service            7
              Nurture            3


2. Team Workload
                         team priority  lead_count
           Account Management   Medium          22
Customer Success (Onboarding)     High          10
             Enterprise Sales     High          11
                 Inside Sales     High          38
                 Inside Sales   Medium          26
            Marketing Nurture      Low          76
                 Reactivation      Low          20
                     Renewals     High           8
                      Service     High           7
                     Win-back     High          15
                     Win-back   Medium           7


3. Renewal Window Value
 renewal_window_value
             507000.0


4. Best Lead Source
     source  total_leads  qualified_leads  qualified_percentage
 Trade Show           30               16                 53.33
   Referral           34               17                 50.00
Paid Search           34               16                 47.06
    Website           40               18                 45.00
    Webinar           34               15                 44.12
    Partner           36               13                 36.11
   Outbound           32                9                 28.13


5. High Severity Open Tickets
lead_id first_name last_name ticket_id severity    status  customer_value
  L0118       Isha    Kapoor    T00042     High      Open        120000.0
  L0139       Emma     Singh    T00053     High Escalated         60000.0
  L0175       Nina     Mehta    T00065     High      Open         60000.0
  L0228       Hana      Khan    T00079     High Escalated         24000.0
  L0133      Rohan     Brown    T00049     High Escalated         12000.0
  L0037       Kabir      Roy    T00017     High      Open          5000.0
  L0123        Dev     Patel    T00044     High      Open          5000.0

END OF ANALYTICS RESULTS
*/
