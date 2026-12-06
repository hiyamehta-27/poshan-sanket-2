# Poshan Sanket 2.0 — Team NOESIS

Plain-English project plan & roadmap: [Poshan_Sanket_2_0_Team_Plan.docx](./Poshan_Sanket_2_0_Team_Plan.docx) | [poshan_sanket_2_0_team_plan.md](./poshan_sanket_2_0_team_plan.md)  
Full architecture blueprint: [poshan_sanket_2_0_blueprint.md](./poshan_sanket_2_0_blueprint.md)

---

## Quick Start (Run on Your Laptop in 2 Commands)

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the app:
   ```bash
   python run.py
   ```
3. Open **`http://127.0.0.1:8000`** in Chrome or Edge.

---

## Project Folder Structure

```text
childcare/
├── run.py             # One-command server launcher (http://127.0.0.1:8000)
├── requirements.txt   # Python dependencies
├── frontend/          # Clean 6-tab UI (Maps, Charts, Checkup, Diet & Voice, Routing, Ledger)
├── backend/           # FastAPI server (WHO rules, ML inference, T1 Privacy, T3 Routing & Escrow)
├── ml/                # Village Condition ML + Child Risk ML + WHO LMS tables + IFCT foods + FedAvg
└── database/          # SQLite database & schemas (auto-created & seeded on first run)
```
