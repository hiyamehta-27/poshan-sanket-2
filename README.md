# Poshan Sanket 2.0 — Team NOESIS

Plain-English project plan & roadmap: [Poshan_Sanket_2_0_Team_Plan.docx](./Poshan_Sanket_2_0_Team_Plan.docx) | [poshan_sanket_2_0_team_plan.md](./poshan_sanket_2_0_team_plan.md)  
Full architecture blueprint: [poshan_sanket_2_0_blueprint.md](./poshan_sanket_2_0_blueprint.md)

---

## Project Folder Structure

```text
childcare/
├── frontend/          # Single React + Tailwind app (Phone + Laptop views)
│   └── src/modules/
│       ├── aww-field/       # Teammate 1: 90s checkup, offline sync, P/X list, QR card
│       ├── ai-advisor/      # Teammate 2: Village profile, child comparison, diet + voice
│       └── routing-ledger/  # Teammate 3: Facility map, case tracker, 3-step food ledger
├── backend/           # Single Python (FastAPI) server
│   ├── core/                # Shared DB connection, login/roles, privacy vault, audit logs
│   └── routers/
│       ├── identity.py      # Teammate 1 APIs
│       ├── intelligence.py  # Teammate 2 APIs
│       └── routing_ledger.py# Teammate 3 APIs
├── ml/                # Teammate 2: Village Condition ML + Child Risk ML + WHO math + FedAvg
├── database/          # Shared PostgreSQL table scripts (schema.sql & seed data)
└── .github/           # Pull Request checklist
```

---

## Git Branching Rules (For All 3 Teammates)

| Branch | Purpose | Who Pushes Here |
| :--- | :--- | :--- |
| `main` | Clean, working demo code only | Merged from `dev` via Pull Request |
| `dev` | Shared testing branch where all 3 parts connect | Merged from `feat/*` branches via Pull Request |
| `feat/t1-field-identity-security` | Child entry, offline app, QR card, duplicate match, privacy vault | Teammate 1 |
| `feat/t2-village-ml-diet-voice` | Village Condition ML, Child Comparison ML, diet & voice helper | Teammate 2 |
| `feat/t3-routing-cases-ledger` | Facility map, disease allocation, case tracker, food anti-cheat & bonuses | Teammate 3 |

### Daily Workflow for Each Teammate
1. Switch to your branch and get latest updates from `dev`:
   ```bash
   git checkout feat/t1-field-identity-security   # (use your own branch name)
   git pull origin dev
   ```
2. Work only inside your folders so you don't overwrite a teammate's code.
3. Save and push your work:
   ```bash
   git add .
   git commit -m "short message describing what you added"
   git push origin feat/t1-field-identity-security
   ```
4. On GitHub, open a **Pull Request (PR)** from your `feat/...` branch into **`dev`** (never directly into `main`).
5. Once all 3 parts work together on `dev`, open one PR from **`dev` → `main`** before the demo.
