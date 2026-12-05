# Poshan Sanket 2.0 — Simple 3-Person Technical Plan & Build Roadmap

> **Goal:** Build a fast, accurate, zero-redundancy **working prototype** for **Poshan Sanket 2.0** divided cleanly among **3 teammates**, written in plain, easy-to-understand language.

---

## 1. Simple Tech Stack (Basic, Fast & ML-Friendly)

To avoid building things twice or managing complicated servers, the whole team uses **one website**, **one Python server**, and **one database**:

| Layer | Tool to Use | Why It's Best for a Prototype (No Redundancy) |
| :--- | :--- | :--- |
| **Website / App Screens (Frontend)** | **React + Tailwind CSS** | **One single app** that works on phones (Anganwadi workers) and laptops (doctors & officers). Each user simply sees different screens after logging in. |
| **Offline Phone Storage** | **Browser Local Storage (Dexie)** | Saves entries safely on the worker's phone when there is no internet and automatically uploads them when signal returns. |
| **Maps & Charts** | **Leaflet (OpenStreetMap) + Recharts** | Free interactive map for clinics/centres and clean charts for growth/audit tracking. |
| **Server + AI Engine (Backend)** | **Python (FastAPI)** | Since all AI/ML models run in Python, using Python for the server too means **no separate backend languages**—API, medical rules, ML models, and diet helper run together cleanly. |
| **Database (DBMS)** | **PostgreSQL** | **One database for everything:** stores child records, village benchmarks, clinic facility lists, AND tamper-proof food/payment receipts (using digital fingerprints instead of a heavy blockchain server). |
| **AI / Machine Learning** | **WHO Math Rules (Python) + LightGBM** | Exact medical math catches emergencies with 100% accuracy; **LightGBM** runs fast on tables/numbers for both the **Village Condition Model** and **Child Risk Model**. |
| **Diet Plan + Local Voice** | **Gemini / Groq LLM + Voice API (Bhashini / Browser Speech)** | Turns nutrient gaps into simple local recipes and plays them as voice notes in Marathi, Hindi, Gujarati, etc. |
| **Data Security** | **Password/Role Tokens (JWT) + Secret ID Vault + Encryption** | Hides real IDs, never copies Aadhaar, locks offline phone data, and logs every view of a child's file. |

---

## 2. How the System Works (Big Picture)

1. **Field Worker enters child data (even offline):** Weight, height, blood level (Hb), symptoms, and house visit status.
2. **ML Model 1 (Village Benchmark)** scores the *village's current condition* using terrain, local crops, temperature/weather, water/soil quality, and past health history.
3. **ML Model 2 (Child Risk + Comparison)** checks the *child* using exact WHO rules + symptoms, **compares the child against the Village Benchmark**, flags risks (Red / Amber / Watch / Green), and recommends exact **diet changes** using local village food.
4. **Smart Centre & Facility Mapper** maps *all* NITI Aayog hubs, Anganwadi centres, clinics, labs, nutrition centres (NRCs), Poshan Vatikas, and women's SHG kitchens—and sends the child to the **exact right centre based on their specific disease/need and what that centre actually has**.
5. **Anti-Cheat Food & Reward Tracker** ensures rations aren't stolen (using a 3-step check) and pays Anganwadi workers fairly for real recoveries.

---

## 3. Division of Work: 3 Teammates (Who Builds What)

Each teammate owns **one complete vertical slice** (their own screens + server routes + database tables + logic/AI/security) so all 3 can build at the same time.

---

### Teammate 1: Child Entry, Offline App, Duplicate Matching & Data Security
*You make sure every child is found, measured accurately in 90 seconds (even with no internet), and their identity stays private.*

#### A. Frontend (Screens You Build)
1. **Login Screen (Role-Based):** Separate views for Anganwadi Worker (AWW), Nurse/Supervisor, Block Doctor, District Officer, and Public Village Board.
2. **90-Second Child Checkup Screen:** Simple tap-based form for weight, height/length, blood level (Hb), and symptoms. Includes **"Simulate Bluetooth Device"** buttons (Smart Scale, Length Board, Painless Hb Scanner) so you can demo zero-typing auto-fill.
3. **House Visit Tracker (`P` / `X` Marking):** List of all houses in the village marked as:
   * `P` = Checked this month
   * `X-L` = Locked house, `X-M` = Migrated for work, `X-H` = Hesitant/Refused
   * Generates a separate **"Catch-Up Team" list** showing only the `X` houses.
4. **QR Child Passport:** Creates and scans a QR code for migrating families so the next village's Anganwadi centre gets their child's history right away.

#### B. Backend (Server Logic You Build)
1. **Smart Record Matcher:** Connects sample hospital birth records, vaccination lists, and Anganwadi lists. Matches exact Health IDs first, then checks similar mother names/birthdays/villages so no newborn is missed and no child is counted twice. Unsure matches go to a Supervisor check list.
2. **Mistake Catcher (Data Quality Check):** Checks measurements at entry—if weight/height looks physically impossible (e.g., baby shrank or grew impossibly fast), it warns the worker to re-measure without blocking emergency care.

#### C. Database & Data Security (Shared Foundation You Own)
1. **Secret ID Vault (`identity_vault` table):** Never stores Aadhaar. Replaces real Health/Birth IDs with secret random codes so names and government IDs stay separated.
2. **Role Permissions:** Makes sure an Anganwadi worker only sees her village's names (and localized flag reasons, not full private maternal medical files), while District Officers only see totals without names.
3. **Who-Saw-What Log (`audit_logs` table):** Automatically records `(who viewed, role, when, why)` every time a named child record is opened.
4. **Encrypted Offline Phone Storage:** Scrambles saved worklists on the phone using browser encryption so lost phones don't leak data.

---

### Teammate 2: Village Condition ML, Child Comparison ML, Diet Helper & Voice AI
*You build the "brain": one ML model for the village's condition, one ML model for the child compared against that village, plus the local diet & voice advisor.*

#### A. Frontend (Screens You Build)
1. **Village Condition & Benchmark Card:** Shows the selected village's live condition score and risk profile based on terrain, temperature/season, local agriculture, water/soil issues, and past disease history—plus a **"Switch Region"** dropdown (e.g., *Nandurbar Tribal Hills* vs. *Sheopur Forest* vs. *Himalayan Mountains* vs. *Gujarat Plains*) to prove the app adapts instantly without code changes.
2. **Child Health & Benchmark Comparison View:** Shows:
   * Child's status (**Red / Amber / Watch / Green**) and **Top 3 Reasons** why they were flagged.
   * Side-by-side comparison: *Child's current nutrients/growth vs. What is normal/risky in this village's current season*.
3. **Local Diet & Voice Helper Card:** Shows the exact daily food gap (e.g., *"Needs +9g protein, +6mg iron"*) and a simple home recipe using cheap local crops, with a **"Play Voice Message"** button in the mother's language.
4. **Cross-Village Learning Panel:** Shows two districts sharing patterns they discovered (without sharing any child's personal data).

#### B. AI / ML Models & Backend Logic (You Build)
1. **ML Model 1 — Village Condition & Benchmark Model (LightGBM / Scoring Model):**
   * **Inputs:** Terrain type (hill/forest/floodplain/arid), local agriculture & seasonal crop calendar, current temperature & rainfall/lean-season status, water/soil toxicity (fluoride, arsenic, low iodine), and village past history (past monsoon diarrhea waves, anemia %, stunting rates).
   * **Output:** Predicts the **Village Condition Risk Level** and sets the **Village Benchmark** (expected nutrient gaps and top hidden disease risks for that village right now—for example, *high monsoon diarrhea + zinc loss* in tribal forests vs. *low iodine/goitre risk* in mountains vs. *protein/B12 gap* in vegetarian cereal belts).
2. **Fixed Medical Rules (Always Run First):** Exact Python WHO growth-chart math (`weight-for-height`, `height-for-age`, `weight-for-age`) with separate safety rules for babies `0–5 months` and `6–23 months`. Emergencies get an instant **Red** flag with zero ML delay.
3. **ML Model 2 — Child Risk & Benchmark Comparison Model (LightGBM + Explainability):**
   * **Inputs:** Child's age, growth speed, blood Hb, birth weight, symptoms (pallor, neck swelling, bowed legs, diarrhea, fatigue, junk food intake) **+ the Village Benchmark from ML Model 1**.
   * **What it does:** Compares the child against **both** medical standards and their **village's benchmark** to spot hidden issues early (e.g., spotting *possible Sickle-Cell Trait* in Nandurbar before giving heavy iron doses, *Goitre risk* in Uttarakhand, or *early obesity/sugar risk* in peri-urban belts). Outputs simple plain-English reasons (*never claims to replace a doctor—always says "Needs Assessment"*).
4. **AI Diet Change & Voice Generator:**
   * Calculates what the child is missing compared to the benchmark, checks what the village farmers/women's groups currently have in stock (e.g., bajra, moong, drumstick leaves, groundnuts, eggs), generates a low-cost household recipe (*"1 katori sprouted moong-bajra khichdi + 1 tsp oil + drumstick leaf paste"*), and converts it to a 30-second local-language voice message.
5. **Cross-Village "Common Brain" Script:** Simulates 2 districts training separately and sharing only model updates and mistake alerts (e.g., *"High measurement errors in under-3-month babies detected—send calibration alert to other blocks"*).

#### C. Database Tables You Own
* `village_conditions` (terrain, temperature, agriculture, water/soil quality, past history, ML benchmark output).
* `local_foods` (simple nutrition values of local Indian crops & SHG stock).
* `child_assessments` (WHO scores, ML risk tags, benchmark comparison, top 3 reasons, suggested diet changes).

---

### Teammate 3: Multi-Centre Facility Mapping, Disease-Based Allocation, Case Tracking & Anti-Cheat Ledger
*You connect every sick child to the exact right centre (not just hospitals!), track them until recovery, and stop food/money leakage.*

#### A. Frontend (Screens You Build)
1. **All-Institutes Facility Map (Leaflet):** Plots **every** support centre in the block—not just hospitals:
   * **NITI Aayog Aspirational Block Hubs** (monitoring KPIs & block shortages)
   * **Anganwadi Centres (AWCs)** & **Poshan Vatikas** (nutri-gardens) & **Women's SHG Kitchens**
   * **Health & Wellness Centres (HWCs) / Sub-Centres**
   * **PHCs / CHCs** (clinics & testing labs)
   * **Nutrition Rehabilitation Centres (NRCs)** & **Mobile Medical Units (MMUs)**
   * Shows live status of each centre: free beds, doctor/nurse on duty, therapeutic food (RUTF), iron/zinc stock, lab kits, and a **"Monsoon Road Blocked"** toggle for live demos.
2. **Case Tracker & Escalation Board:** Shows every flagged child moving through clear steps: `Flagged → Visited → Doctor Checked → Referred → Follow-Up Done → Recovered`. Includes a strict lock: **a worker cannot mark a case "Closed" by just tapping a button**—they must attach proof (doctor assessment or improved follow-up weight).
3. **Anti-Cheat Food & Payment Screen (Triple-Lock):**
   * *Check 1 (Supply):* Women's SHG / supplier scans bag QR + enters exact `kg` weighed.
   * *Check 2 (Mothers' Committee):* 2 village mothers (*Matru Samiti*) tap/sign off that the food actually arrived and was served.
   * *Check 3 (Auto Audit):* System compares `kg` delivered vs. number of children fed. If **more than 5% is missing**, payment **freezes automatically** and alerts vigilance! If everything matches, it releases payment to the SHG and adds bonus points for the Anganwadi worker.
4. **Village Wall & Sector Audit View:**
   * Public **Poshan Jan Sunwai** board (no child names—only totals like *"12 recovered, 3 in care, 100% SHG payments cleared"*).
   * Quarterly **4-of-19 Sector Audit** screen showing whether any centre's scales/measurements need recalibration (triggers training/equipment repair, never pay cuts).

#### B. Backend (Server Logic You Build)
1. **Disease-to-Facility Smart Allocator:** Instead of sending every child to a hospital, matches the child's **specific condition** to the **right centre and available facility**:
   * *Severe wasting + medical danger / baby under 6 months* → Nearest **NRC** with a free bed & paediatrician (auto-reserves bed for 24h; if full or road blocked, automatically overflows to the next open NRC and alerts Block Doctor).
   * *Mild/Uncomplicated wasting (child has good appetite)* → Assigned to local **Anganwadi Centre + SHG Kitchen / Poshan Vatika** for home-care nutritious meals + 72-hour nurse follow-up (keeps hospitals free for critical kids!).
   * *Suspected Goitre / Sickle-Cell / Fluorosis / Severe Anemia* → Nearest **HWC or PHC** that specifically has the required blood/lab kit.
   * *Overweight / Junk-food risk / Maternal Diabetes* → **HWC/PHC** nutrition & glucose clinic + local diet plan.
   * *Centre Shortages → NITI Aayog / Block Hub:* Logs broken scales, empty medicine shelves, or absent doctors as *manager delays* so Anganwadi workers aren't blamed.
2. **Automatic Escalation Timer:** Runs in the background—if a **Red** case isn't checked within 48 hours (or **Amber** within 7 days, or food/scale shortage >48–72 hours), automatically escalates it up the chain (Supervisor → Block Doctor → District Collector).
3. **Tamper-Proof Receipt Chain:** Saves every food delivery and mother sign-off with a `SHA-256` fingerprint linked to the previous row so old records can never be quietly changed.
4. **Anganwadi Bonus Calculator:** Auto-calculates monthly outcome rewards (`+₹50` newborn registered in 7 days, `+₹100` on-time follow-up, `+₹250` child recovers from SAM, `+₹500` high measurement quality score).

#### C. Database Tables You Own
* `centres_and_facilities` (AWC, NITI Aayog hub, HWC, PHC, NRC, MMU, SHG Kitchen, Poshan Vatika + available services, beds, stock, road status).
* `cases` & `escalations` (status, assigned centre, deadlines, proof of closure).
* `food_escrow_ledger` & `worker_incentives` (weights, mother approvals, tamper-proof fingerprints, payouts).

---

## 4. How All 3 Parts Connect (1 Complete Real-Life Flow)

1. **Teammate 1:** Anganwadi worker scans a baby's QR card offline and taps "Simulate Scale & Length Board." App checks for obvious typing errors and syncs securely when internet returns (hiding the real Health ID in the vault).
2. **Teammate 2:** Server runs **ML Model 1** to load that village's current condition (e.g., *Nandurbar monsoon lean season*), then runs WHO rules + **ML Model 2** to compare the baby against the village benchmark. It flags **Amber (Mild Wasting + Possible Sickle-Cell Anemia)** and generates a Marathi voice recipe using local moong, ragi, and drumstick leaves.
3. **Teammate 3:** Because the baby has mild wasting + anemia (no emergency hospital needed yet), the **Disease-to-Facility Allocator** does *not* waste a hospital bed—it allocates the baby to the **local SHG Kitchen + AWC** for daily fortified meals AND books a **nearby HWC lab slot** for a sickle-cell blood test. Meanwhile, the Mothers' Committee approves the SHG food weight, unlocking payment and adding the worker's on-time bonus.

---

## 5. Step-by-Step Build Roadmap (2-Week Team Workflow)

### Phase 0: Setup Together (Days 1–2)
1. Create **1 shared GitHub repo** with 3 folders: `/frontend`, `/backend`, `/ml`.
2. Spin up **1 PostgreSQL database** (local Docker or free Supabase) and finalize all table names together.
3. Create empty placeholder API routes in FastAPI (`/identity`, `/intelligence`, `/routing-ledger`) so every teammate knows the exact JSON format the others will send and receive.

### Phase 1: Build Your Own Parts in Parallel (Days 3–8)
* **Teammate 1:** Build login/role guard, secret ID vault, audit logger, fuzzy duplicate matcher, offline phone storage, `P`/`X` house list, QR passport, and the 90-second checkup screen.
* **Teammate 2:** Generate clean realistic sample data for 4–5 Indian village clusters + children; train **ML Model 1 (Village Condition)** and **ML Model 2 (Child Risk + Benchmark Comparison)**; code WHO Z-score math; wire up the diet change + voice output; write the 2-district cross-learning script.
* **Teammate 3:** Seed the map with NITI Aayog hubs, AWCs, HWCs, PHCs, NRCs, Poshan Vatikas, and SHG kitchens; build the disease-to-facility allocator + overflow logic; build the proof-locked case tracker + timers; build the 3-step food payment freeze (>5% mismatch) + worker bonus calculator + Village Wall.
* *(Pro Tip: While Teammate 2 trains the ML models, Teammates 1 and 3 use simple dummy Red/Amber results so nobody waits!)*

### Phase 2: Connect & Test Security (Days 9–11)
1. **Wire the full loop:** Checkup Form (T1) → Village + Child ML & Diet (T2) → Disease-to-Facility Allocation + Case + Bonus (T3).
2. **Security Check:**
   * Try logging in as an Anganwadi worker and verify District Officer/Doctor data is blocked.
   * Confirm zero Aadhaar fields exist in the database.
   * Open a child's profile and verify a row is automatically added to `audit_logs`.
   * Check that no code or config is duplicated across folders.

### Phase 3: Practice the 4 Live Demo Scenarios (Days 12–14)
1. **No-Internet Rescue & Hospital Overflow:** Turn off Wi-Fi → measure a critical baby → turn Wi-Fi on → watch it sync, flag **Red**, reserve an NRC bed → mark that NRC "Full / Road Blocked" and watch it instantly reroute to the next open NRC.
2. **Disease-Specific Centre Allocation (Not Just Hospitals):** Show a mild-wasting child with anemia getting routed to the **local SHG Kitchen/AWC** for meals + **HWC Lab** for a blood test, leaving hospital beds free for critical babies.
3. **Village Benchmark Switch:** Switch from *Nandurbar* to *Uttarakhand* → watch **ML Model 1** update the village condition (from tribal monsoon/sickle-cell risk to cold/iodine-deficiency risk), **ML Model 2** re-evaluate the child against the new benchmark, and the **Diet Helper** change the local recipe and voice note.
4. **Food Theft Auto-Freeze + Cross-Village Learning:** Enter `100 kg` supplied vs. `85 kg` approved by mothers → watch the payment **freeze automatically** (`15% > 5%`). Then run the 2-district learning script to show District A's measurement mistake warning District B without sharing any child's identity.

