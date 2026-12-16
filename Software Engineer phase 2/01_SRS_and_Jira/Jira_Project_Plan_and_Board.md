# Jira Project Plan & Agile Scrum Board Documentation
## FreshCart Online Food Shopping Platform (Project Key: `FC`)

This folder provides a Jira-ready Agile backlog (`Jira_Backlog_Import.csv`) and visual Scrum Board (`Jira_Scrum_Board_Overview.png`) aligned 1:1 with the IEEE SRS v2.0 (`FR-1` to `FR-41` and `NFR-1` to `NFR-30`).

---

## 1. Release Summary & Sprint Breakdown
- **Project Key:** `FC` (FreshCart)
- **Methodology:** 4 Two-Week Scrum Sprints (Total: **8 Epics**, **22 User Stories**, **130 Story Points**)
- **Completion Status:** **100% Done** — Every story links directly to implemented MVC modules and verified pytest cases.

| Sprint | Focus Area | Epics / Stories | Story Points | Status |
| :--- | :--- | :--- | :---: | :---: |
| **Sprint 1** | Foundation, Auth & Discovery | Epics 1 & 2 (`FC-1`..`FC-7`) | 33 | Done |
| **Sprint 2** | Cart, Checkout & Payments | Epics 3 & 4 (`FC-8`..`FC-12`) | 29 | Done |
| **Sprint 3** | Order Lifecycle, Vendor & Courier | Epics 5, 6 & 7 (`FC-13`..`FC-17`) | 40 | Done |
| **Sprint 4** | Admin, Reports, Support, RTL & QA | Epic 8 (`FC-18`..`FC-22`) | 28 | Done |

---

## 2. How to Import `Jira_Backlog_Import.csv` into Jira Cloud (5 Steps)
1. Open Jira Cloud $\to$ **Settings (Gear Icon)** $\to$ **System** $\to$ **External System Import** $\to$ **CSV**.
2. Upload `01_SRS_and_Jira/Jira_Backlog_Import.csv`.
3. Select target Scrum project (**FreshCart / FC**).
4. Verify column mappings (`Issue Type`, `Summary`, `Description`, `Epic Name`, `Epic Link`, `Priority`, `Story Points`, `Sprint`, `Labels`, `Status`, `Component`).
5. Click **Begin Import** — all 8 Epics, 22 Stories, sprints, and statuses populate automatically on the Scrum Board.
