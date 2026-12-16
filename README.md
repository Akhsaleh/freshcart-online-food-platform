# FreshCart — Online Food Shopping Platform
**Course:** Software Engineering I (Phase 1 & Phase 2 Complete Engineering Package)

[![FreshCart CI (Phase 2 Pytest Suite)](https://github.com/Akhsaleh/freshcart-online-food-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/Akhsaleh/freshcart-online-food-platform/actions/workflows/ci.yml)

**FreshCart** is a bilingual (**English LTR / Arabic RTL**) multi-vendor online food & grocery marketplace supporting **Customers**, **Vendors**, **Delivery Agents**, and **Administrators**. This repository contains **both Phase 1 (Analysis & Design)** and **Phase 2 (Architecture, MVC Implementation, Design Patterns, Testing, Demo Video & A1 Poster)**.

---

## Repository Structure

| Folder / File | Phase | Contents |
| :--- | :---: | :--- |
| `Software Engineer phase 1/` | Phase 1 | Initial IEEE 830 SRS, Use Cases (`UC0`–`UC7`), Activity Diagrams (`AD1`–`AD11`), Class Diagrams (`CD1`–`CD2`), 24-table SQL DDL (`schema.sql`), Phase 1 Report & Guide PDF |
| `Software Engineer phase 2/01_SRS_and_Jira/` | Phase 2 | Updated IEEE 830 SRS v2.0 (`.docx` + `.md`), Jira Cloud Backlog CSV (8 Epics, 22 User Stories), Scrum Board visual |
| `Software Engineer phase 2/02_Updated_Phase1_Diagrams/` | Phase 2 | Fixed Phase 1 gaps: `AD12`, full 24-table `ERD_Relational_Schema_v2.png`, `CD1/CD2_Updated`, 10 formal Use Case descriptions |
| `Software Engineer phase 2/03_Sequence_and_SSD_Diagrams/` | Phase 2 | 4 System Sequence Diagrams (`SSD1`–`SSD4`) & 6 Object Sequence Diagrams (`SD1`–`SD6`) |
| `Software Engineer phase 2/04_System_Architecture/` | Phase 2 | 4-Tier Layered, MVC & Event-Driven Architecture (`ARCH1`–`ARCH3`) mapped to NFRs |
| `Software Engineer phase 2/05_MVC_Implementation_Class_Diagram_and_Patterns/` | Phase 2 | MVC Implementation Class Diagrams (`MVC_CD1`, `MVC_CD2`) & **4 Applied Design Patterns** (`Singleton`, `Observer`, `Strategy`, `Factory Method`) |
| `Software Engineer phase 2/06_Additional_UML_Diagrams_Bonus/` | Bonus | 2 Object Diagrams (`OBJ1`–`OBJ2`) & 3 Communication Diagrams (`COMM1`–`COMM3`) |
| `Software Engineer phase 2/07_Frontend_Design_Screenshots/` | Phase 2 | 17 Desktop, Arabic RTL & Mobile (`390×844`) UI screenshots |
| `Software Engineer phase 2/08_Testing_and_Demo_Video/` | Phase 2 | 36-case Test Plan (`.docx`), Pytest log (`36/36 passed`), and live recorded `Manual_Test_Execution_Demo.mp4` |
| `Software Engineer phase 2/09_Project_Poster_Bonus/` | Bonus | Print-ready A1 Project Poster PDF & PNG preview |
| `Software Engineer phase 2/10_Discussion_Showcase_Pack/` | Prep | Curated 12-diagram showcase folder & Team Study Guide |
| `Software Engineer phase 2/implementation/` | Phase 2 | Working Python + Flask MVC web app (8 tested modules, 24-table 3NF DB, Bootstrap 5.3 LTR/RTL, 36 Pytest cases) |

---

## Quick Start (Run Phase 2 Web App & Tests)

```bash
cd "Software Engineer phase 2/implementation"
pip install -r requirements.txt
python -m pytest -v
python run.py
```

Open `http://127.0.0.1:5055` and use the quick demo login buttons on `/login` (password for all demo accounts: `Password123!`):
- **Customer:** `customer@freshcart.eg`
- **Vendor:** `vendor@freshcart.eg`
- **Delivery Agent:** `driver@freshcart.eg`
- **Administrator:** `admin@freshcart.eg`
