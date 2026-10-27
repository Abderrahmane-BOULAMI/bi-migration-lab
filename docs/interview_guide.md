# User interview guide

Used in the as-is phase with the key users of each report (one interview of 45 minutes per role). The answers
feed the needs matrix below and the [backlog](backlog.md). This is a guide, not a record of interviews.

## Before the interview

* Open the report with the user and note the filters and exports they actually use.
* Pull the last three months of the report so figures can be discussed concretely.

## Questions

**Use**
1. Which decisions do you take with this report, and how often?
2. Which three figures do you look at first? Which ones do you never look at?
3. Do you export the report? What do you do with the export (Excel model, slide, email)?

**Trust**

4. Has a figure ever surprised you? What did you do to check it?
5. Do you compare this report with another source (ERP transaction, another team's file)? Do they agree?
6. Which definitions do you rely on (for example: is freight per order or per line, is margin at standard cost)?

**Gaps**

7. What question can you not answer today without asking someone?
8. What would you like to see at a finer level (product, territory, week, operation)?
9. How fresh does the data need to be: nightly, hourly, live?

**Change**

10. What must stay exactly as it is in the new dashboard?
11. Who else should we talk to?

## Needs matrix

| Need | Role | Today | Priority (must / should / could) | KPI or field | Acceptance check |
|---|---|---|---|---|---|
| | | | | | |

Every "must" becomes a user story with an acceptance check that can be automated (a parity KPI, a dbt test or a
LookML field).
