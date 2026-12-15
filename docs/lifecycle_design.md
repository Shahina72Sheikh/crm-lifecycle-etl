
# CRM Lifecycle Design

## 1. Lifecycle Stages

| Lifecycle Stage | Entry Condition | Responsible Team |
|---|---|---|
| Subscriber | New lead with no sales activity | Marketing Nurture |
| MQL | Lead score is 30 or above | Inside Sales |
| SQL | Lead score is 60 or above or status is Qualified | Inside Sales |
| Opportunity | Lead has an open opportunity | Inside Sales / Enterprise Sales |
| Customer - Onboarding | Customer purchased within last 30 days | Customer Success |
| Customer - Active | Customer has an active subscription | Account Management |
| Renewal | Contract ends within 90 days | Renewals |
| Win-back | Contract has expired or lead was lost | Win-back |
| Dormant | No activity for more than 90 days | Reactivation |
| Disqualified | Lead is disqualified | Marketing Nurture |
| Customer - Service | Customer has a high-severity open ticket | Service |

## 2. Lead Scoring

The following weights are used:

| Activity | Score |
|---|---:|
| Web Visit | 3 |
| Email Open | 1 |
| Form Submit | 8 |
| Call | 10 |
| Meeting | 15 |
| Demo Request | 20 |

The total lead score is capped at 100.

## 3. Routing Priority

The routing priority is:

1. High severity open support ticket.
2. Existing customer and renewal status.
3. Open sales opportunity.
4. Lost or disqualified status.
5. SQL qualification.
6. MQL qualification.
7. Dormant lead.
8. Subscriber or nurture.

A lead is assigned to exactly one lifecycle stage and one team.

## 4. Business Rules

1. A lead with an order is considered a customer.
2. A contract ending within 90 days enters the renewal stage.
3. A high-severity open ticket receives Service priority.
4. A lead score of 60 or above qualifies as SQL.
5. Leads with missing or invalid emails are quarantined.

## 5. Business Questions

1. Should the SQL score threshold be 60 or another value?
2. Should the renewal window be 90 days?
3. Should all high-severity tickets receive immediate Service priority?
