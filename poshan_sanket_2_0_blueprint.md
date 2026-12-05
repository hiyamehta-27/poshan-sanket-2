# POSHAN SANKET 2.0 — Gram-Swaraj Adaptive Maternal & Child Nutrition Ecosystem

> **Competition Alignment:** Techfest 2026–27 (IIT Bombay) — *The India @ 71/100 Challenge*, Theme 1: **Maternal & Early Childhood Nutrition** | Team **NOESIS** (`TM-AF37CF1EA8A`, SPIT Mumbai).  
> **Evolution from Round 1:** Builds directly on [Poshan Sanket 1.0](file:///c:/Users/LENOVO/Desktop/childcare/India71_100_TM-AF37CF1EA8A.pdf) (surveillance discrepancy resolution, ABDM/FHIR interoperability, age-specific clinical rules, closed-loop escalation) and expands it into a **village-personalized, corruption-resistant, federated-intelligence ecosystem** uniting **Digital Public Infrastructure (DPI)** with **Pulse Polio field rigor** and **Gandhi ji's Gram Swaraj**.

---

## 1. Unified System Orchestration: Technology vs. On-Ground Implementation

To satisfy the Techfest mandate—*"strengthen what already exists rather than reinventing it"* and *"submit a concrete technical architecture, not a policy recommendation alone"*—every capability is strictly split into a **Technology Layer (Digital Infrastructure & AI)** and an **On-Ground Implementation Layer (Human & Gram Swaraj Operations)**.

```mermaid
flowchart LR
    subgraph ON_GROUND["ON-GROUND IMPLEMENTATION LAYER (Gram Swaraj + Pulse Polio DNA)"]
        direction TB
        G1["Microplanning & X/P Door Marking<br/>(Zero missed or migrant households)"]
        G2["AWW + ASHA + ANM Field Kit<br/>(BLE scale, ultrasonic board, NFC card)"]
        G3["Poshan Ravivar + B-Team Mop-Up<br/>(Monthly surge + local healer/elder trust)"]
        G4["Ann-Swaraj Supply & Care<br/>(Women SHG kitchens, Poshan Vatika, NRC)"]
        G5["Gram Sabha Social Audit<br/>(Poshan Jan Sunwai & Village Wall)"]
        G1 --> G2 --> G3 --> G4 --> G5
    end

    subgraph TECH_LAYER["TECHNOLOGY LAYER (Poshan Sanket 2.0 Core)"]
        direction TB
        T1["Layer 1: Village Genome & Data Fusion<br/>(Poshan Tracker, RCH, NFHS, NITI Aayog, Soil/Water)"]
        T2["Layer 2: Hybrid Clinical Guardrails + Triple-Burden ML<br/>(Undernutrition, Overnutrition, Hidden Hunger)"]
        T3["Layer 3: Voice AI Advisor (Bhashini)<br/>(Local-crop meal plans & gap alerts)"]
        T4["Layer 4: Smart Facility Router & Dual Escalation<br/>(Live NRC/PHC bed, stock & travel-time graph)"]
        T5["Layer 5: Anti-Corruption Ledger & e-RUPI Escrow<br/>(Triple-Lock attestation + auto AWW DBT)"]
        T6["Layer 6: Federated Common Brain<br/>(Cross-village mistake immunity, DPDP-safe)"]
        T1 --> T2 --> T3 --> T4 --> T5 --> T6
    end

    G2 -- "BLE / Offline Encrypted Sync / SMS / LoRa" --> T1
    T3 -- "Local-Language Voice Nudges & Worklist" --> G2
    T4 -- "Matched Referral Slot & Ambulance Trigger" --> G4
    G4 -- "QR Batch + Scale + Matru Samiti Sign-Off" --> T5
    T5 -- "Instant Milestone DBT & SHG Escrow Release" --> G4
    T6 -- "Updated Risk Priors & Diet Playbooks" --> T2
```

### Side-by-Side Architecture Separation

| Domain | Technology Layer (What Software & Hardware Do) | On-Ground Implementation Layer (What People & Institutions Do) |
| :--- | :--- | :--- |
| **Beneficiary Discovery** | Birth handshake (RBD 2023 + RCH + U-WIN), scored deduplication, migrant QR/NFC Poshan Passport | Pulse Polio-style hamlet microplanning, outer-wall `P` / `X` service-status marking, **B-Team** mop-up visits |
| **Measurement & Triage** | BLE auto-capture from scale/infantometer, WHO implausibility checks, Hybrid Clinical Rules + Triple-Burden ML | AWW/ASHA conducts 90-second contactless/low-pain check at AWC/VHND; ANM/MO confirms Red flags |
| **Personalized Care & Diet** | **Village Genome** + **AI Meal Agent** generates hyper-local recipes from village harvest & water profile | **Poshan Vatikas** (community nutri-gardens) & women's SHGs cook/supply local fortified meals |
| **Supply Chain & Pay** | Permissioned consortium ledger + **Triple-Lock** smart escrow + programmable **e-RUPI / PFMS DBT** | **Matru Samiti** (Mothers' Committee) verifies meal weight & quality; SHG farmers supply raw grains directly |
| **Accountability & Learning** | Dual-track **Escalation Matrix** (clinical + supply/corruption) + **Federated Common Brain** | Monthly **Gram Sabha Social Audit** (*Poshan Jan Sunwai*); quarterly independent blinded sector audits |

---

## 2. The "Village Genome": Hyper-Local Contextual Intelligence

National nutrition apps treat a child in coastal Kerala, tribal Nandurbar, and high-altitude Ladakh identically. Poshan Sanket 2.0 builds a **Village Digital Twin ("Village Genome")** by ingesting public datasets via automated ETL pipelines:

* **Data Sources Fused:** NITI Aayog *Aspirational Blocks KPIs*, *Poshan Tracker / ICDS-CAS*, *NFHS-5 & NFHS-6*, *Mission Poshan 2.0* guidelines, *ICMR-NIN Indian Food Composition Tables (IFCT)*, *Soil Health Card / Dept. of Agriculture cropping calendars*, *Central Ground Water Board (CGWB)* aquifer toxicity maps, *Jal Jeevan Mission (JJM)* water quality logs, and *IMD* seasonal rainfall/lean-period feeds.

### Regional Agro-Ecological & Disease Profiles (Model Priors)

| Agro-Climatic / Cultural Cluster | Dominant Terrain & Farming/Diet Pattern | Hidden Risk & Disease Proneness | Village-Personalized AI Intervention |
| :--- | :--- | :--- | :--- |
| **Gujarat / Rajasthan Vegetarian Cereal Belt** | Semi-arid; wheat/bajra/milk-tea; strict vegetarian dietary norms | **Protein-quality gap (Lysine/Methionine)**, Vitamin $\text{B}_{12}$ deficiency, **groundwater fluorosis** (bone/dental deformities mimicking/worsening stunting) | Cereal–pulse amino pairing (bajra + moong/chana/soy/groundnut); curd/buttermilk inclusion; JJM low-fluoride source routing + Calcium/Vit-C dietary binders |
| **Himalayan & Sub-Himalayan Belt** *(Uttarakhand, HP, J&K, NE)* | Steep terrain, glaciated/leached soils, goitrogenic brassicas, winter isolation | **Iodine Deficiency Disorders (Simple Goitre, hypothyroidism, cretinism)**, Vitamin D deficiency, hypothermia in LBW infants | Batch-level salt iodization check (rapid test kit at AWC); cooking advisories to reduce goitrogens; winter solar-dried greens & Vitamin D/KMC (Kangaroo Mother Care) alerts |
| **Central & Western Tribal Forest Belt** *(Nandurbar MH, Sheopur MP, Jharkhand)* | Satpura/Vindhya forests; seasonal monsoon cutoffs; single-cereal/mahua reliance; labor migration | **Severe Wasting & Stunting**, **Sickle Cell Anaemia / Trait**, folate deficiency, acute monsoon diarrheal EED (Environmental Enteric Dysfunction) | **Sickle-Cell-aware anaemia triage** (separates genetic haemolytic anaemia from IDA before heavy iron dosing!); forest-produce Poshan Vatika (moringa, mahua-laddu, ragi, amaranth); WASH-first zinc+ORS protocol |
| **Eastern / Coastal Rice-Heavy Floodplains** *(Bihar, Assam, Odisha, WB)* | Flood-prone alluvial plains; polished white rice staple; high groundwater arsenic | **Vitamin A, Zinc, Thiamine ($\text{B}_1$) & Iron deficiency**; seasonal flood-borne cholera/diarrhea driving rapid wasting spikes | Flood pre-positioning of RUTF/ORS; parboiled/fortified rice + drumstick/fish/egg/lentil diversification; arsenic-safe tubewell mapping |
| **Transitioning Peri-Urban & High-Income Rural Belts** *(Punjab, Kerala, Tamil Nadu)* | Sedentary shifts, packaged ultra-processed snacks, sugar-sweetened beverages | **Childhood Overweight/Obesity**, early insulin resistance, **Maternal Gestational Diabetes (GDM)** & PIH alongside persistent maternal anaemia | Overnutrition flag (`WHZ > +2 SD`) triggers sugar/UPF swap; high-protein/high-fiber traditional millets; GDM glucose screening alert at HWC |

---

## 3. Triple-Burden ML Engine & Voice AI Meal Agent

Poshan Sanket 1.0 rightly insisted on *transparent clinical rules before machine learning*. Poshan Sanket 2.0 preserves **Rule-First Clinical Safety** while adding a calibrated **Multi-Task ML & Agentic Layer** covering all **three pillars of malnutrition**:

1. **Pillar 1 — Undernutrition:** Wasting (`WHZ < -2/-3`), Stunting (`HAZ < -2/-3`), Underweight (`WAZ < -2/-3`), Oedema.
2. **Pillar 2 — Overnutrition:** Childhood overweight/obesity (`WHZ > +2/+3`), rapid upward adiposity rebound, maternal pre-eclampsia/GDM risk.
3. **Pillar 3 — Micronutrient Deficiency ("Hidden Hunger"):** Iron-deficiency anaemia (IDA), Iodine/Goitre, Vitamin A, Vitamin D/Rickets, Zinc, Folate/$\text{B}_{12}$.

### How the Hybrid ML + AI Agent Works

```mermaid
flowchart TD
    V["Village Genome Vector<br/>(Soil Iodine, Fluoride, Crop Calendar, Season, Outbreak History)"] --> M
    I["Individual Longitudinal Record<br/>(Age, Trimester, Growth Velocity, Hb, Birth Weight)"] --> M
    S["ASHA/AWW Symptom Checklist<br/>(Pallor, Neck Swelling, Bitot Spots, Bowed Legs, Diarrhea, Appetite, Fatigue)"] --> M

    G["Deterministic Clinical Guardrails<br/>(WHO 2023 / CMAM Red & Amber Rules)"] -->|"Zero ML Delay for Emergencies"| F["Unified Case Action Engine"]

    M["Multi-Task Risk & Symptom-Mapping ML Model<br/>(XGBoost/LightGBM + Bayesian Village Prior, Audited for Caste/Tribe/Sex Fairness)"] -->|"Susceptibility Score + Top Symptom Matches"| A["Poshan AI Advisor Agent"]
    V --> A
    A -->|"1. Gap Diagnosis & Clinical Flag (Never Auto-Diagnoses)"| F
    A -->|"2. Hyper-Local Diet Plan (ICMR-NIN RDA - Local Harvest)"| D["Bhashini Local-Language Voice Note to Mother & AWW"]
```

* **Symptom-to-Disease Mapping (Explainable Triage):** If a child in Uttarakhand presents with sluggishness + neck fullness + stagnant linear growth, the ML model combines the *Village Goitre Prior* with symptom vectors to flag **Suspected IDD/Hypothyroidism** for the Medical Officer (MO)—whereas a child in Nandurbar with pallor + recurrent joint pain + normal dietary iron intake triggers a **Rule-Out Sickle Cell Trait** flag alongside anaemia care.
* **AI Diet & Welfare Gap Agent:**
  * Calculates the exact macro/micronutrient deficit (e.g., *-9g complete protein/day, -6mg bioavailable iron, -150 kcal*).
  * Queries the village's **Live Harvest & SHG Inventory** (e.g., *Is moringa/drumstick in season? Did the SHG mill ragi/roasted Bengal gram this week?*) and generates a **zero-cost/low-cost local meal plan** using household utensils (e.g., *"1 katori sprouted moong-bajra khichdi + 1 tsp groundnut oil + 2 tbsp drumstick leaf paste"*).
  * Outputs via **Bhashini API** as a 30-second WhatsApp/IVR voice note in **Bhili, Gondi, Bundeli, Gujarati, Garhwali, or Marathi**.

---

## 4. Worst-Case "Stress-Test" Pilot Selection

> *"If a bridge holds under a 100-ton monsoon flood, it will hold in summer traffic."*

### Candidate Comparison (Real NFHS-5 & NITI Aayog Data)

| District & Block | Community & Terrain | Key NFHS-5 / Field Indicators | Operational Stressors |
| :--- | :--- | :--- | :--- |
| **Karahal Block, Sheopur (MP)** *(Interior Sahariya hamlets, e.g., Goras / Karahal GP)* | **Sahariya PVTG** (~90% of block); dry deciduous forest & ravines | District NFHS-5: **~53% stunting, ~55% underweight, >78% child anaemia**; interior Sahariya surveys report **>80% stunting/underweight** & ~90% food insecurity | Extreme poverty, seasonal distress migration, severe open-defecation/WASH deficits, acute specialist shortage |
| **Dhadgaon (Akrani) & Toranmal, Nandurbar (MH)** *(e.g., Khadki / Toranmal GP)* | **Bhil & Pawra ST**; steep Satpura mountain plateau | District NFHS-5: **46% stunting** (highest in Maharashtra), **31% wasting, 13% severe wasting, 57% underweight**; 65 infant malnutrition deaths reported to Bombay HC (2025–26) | Monsoon road cutoffs, zero-cellular dead zones, seasonal sugarcane-belt migration, high SAM mortality |

### Dual-Pilot Stress Strategy (Best of Both Worlds for Round 2)
1. **Primary Operational Pilot — Toranmal / Dhadgaon Cluster, Nandurbar (MH):** Preserves full continuity with [Poshan Sanket 1.0](file:///c:/Users/LENOVO/Desktop/childcare/India71_100_TM-AF37CF1EA8A.pdf) (2,563 AWCs, ₹3.9 Cr budget, Maharashtra WCD + Bombay HC accountability urgency). Proves **hardware, offline sync, Satpura terrain routing, and birth-handshake** under extreme acute wasting & monsoon isolation.
2. **Phase-2 Extreme-Stunting Transfer Benchmark — Karahal Block, Sheopur (MP):** Deploys the **exact same software + Common Brain** into India's worst chronic stunting/PVTG pocket (Sahariya belt) to prove **zero-code regional adaptation** (only the *Village Genome* config swaps!).

---

## 5. Anganwadi Worker (AWW) Empowerment, Incentives & Anti-Corruption

### A. Diagnosing Every Frontline Pain Point

1. **Data & Administrative Overload:** Maintaining 11–15 paper registers *plus* Poshan Tracker *plus* election/survey duties.
2. **Digital Exclusion Trap (FRS/OTP Backlash):** Mandatory Facial Recognition System (FRS) & male-phone OTPs fail on ill/aged/pregnant mothers or 2G networks—causing ration denial and punitive show-cause notices against AWWs (challenged in Bombay & Karnataka High Courts).
3. **Faulty Equipment & Measurement Bias:** Broken hanging scales and warped wooden boards cause under-measured lengths and digit preference.
4. **Perverse KPI Pressure:** Aspirational Block / state rankings celebrate *lower* SAM%—pressuring frontline workers to hide or under-report severely wasted children.
5. **Honorarium Delays & Supply Leakage:** Months-long delays on modest honorariums (₹4,500–₹6,000 base + state top-up) while contractors siphon Take-Home Ration (THR) and Mid-Day Meal (PM POSHAN) budgets through ghost attendance and short-weighting.

### B. Making AWWs' Lives Effortless + Redesigning Incentives

* **90-Second "Zero-Typing" Visit:** BLE devices push weight/length/Hb straight into the app; Bhashini voice-to-structured-form fills qualitative observations; offline encrypted storage works without signal.
* **End Punitive Blame:** *Finding* a SAM child **never** reduces an AWW's score or pay; upstream delays (absent MO, empty NRC, missing scale) are timed separately on managers.
* **Outcome-Linked "Poshan-Seva" Micro-Incentives (Automated Monthly DBT):**
  * **+₹50 / child:** Birth-handshake & onboarding within 7 days of delivery.
  * **+₹100 / case:** Timely Red/Amber home follow-up completion within SLA.
  * **+₹250 / recovery:** Verified clinical graduation (`SAM → MAM → Normal`) confirmed by blinded audit.
  * **+₹500 / month:** AWC Data Quality Score >90% (low digit preference, zero implausible jumps).

### C. Anti-Corruption: Permissioned Ledger + "Triple-Lock" Smart Escrow

> **Why Not Public Crypto?** Rural AWCs lack gas fees, crypto wallets, or constant internet. Instead, Poshan Sanket 2.0 uses a **lightweight permissioned consortium ledger (Hyperledger Fabric / Beckn-compliant DPI rail)** integrated with **PFMS & NPCI e-RUPI**—supporting **offline signed receipts** that sync when connectivity returns.

```mermaid
flowchart LR
    S1["Lock 1: Supply Gate<br/>SHG / Vendor scans QR batch +<br/>Smart Scale logs exact kg delivered"] --> SC["Smart Escrow Contract<br/>(PFMS / e-RUPI Rail)"]
    S2["Lock 2: Consumption Gate<br/>Matru Samiti (2 mothers) sign-off +<br/>Offline NFC tap / Group photo count"] --> SC
    S3["Lock 3: Audit Gate<br/>AI stock-vs-beneficiary anomaly check +<br/>Random sector weight audit"] --> SC
    SC -->|"All 3 Locks Green"| P1["Direct SHG / Farmer Cooperative Payout<br/>(Middleman contractor eliminated)"]
    SC -->|"All 3 Locks Green"| P2["Instant Same-Month AWW/Helper<br/>Honorarium + Poshan-Seva Bonus"]
    SC -->|"Weight Mismatch > 5% or Ghost Spike"| ESC["Auto-Freeze Payout &<br/>Vigilance Escalation (24h SLA)"]
```

* **Zero Digital Exclusion:** If FRS/OTP fails, a mother's **offline cryptographic NFC/QR Poshan Card** + **Matru Samiti (Mothers' Committee)** co-signature unlocks rations immediately—never denying food to a hungry child.

---

## 6. Recommended Field Hardware Stack (~₹7,500–₹9,500 / AWC)

| Device | Purpose & Tech Spec | Problem Solved | Est. Unit Cost (Scale) |
| :--- | :--- | :--- | :--- |
| **1. BLE Smart Infant/Child Scale** | 10g precision, motion-lock averaging for squirming infants, rechargeable lithium + solar USB-C, BLE 5.0 | Eliminates manual weight misreading, rounding/digit preference, and typing errors | ~₹2,200 |
| **2. Ultrasonic / Digital Infantometer-Stadiometer** | Foldable rigid board with laser/ultrasonic digital readout + BLE push | Fixes the #1 cause of Poshan Tracker vs. NFHS-6 wasting discrepancy (under-measured infant length!) | ~₹2,800 |
| **3. Point-of-Care Hb Screener** | **Non-invasive optical Hb monitor** (EzeCheck-class) for painless AWW mass screening; **TrueHb BLE** (micro-invasive reflectance) at ANM/HWC | Catches hidden anaemia early without needle-fear dropout | ~₹2,000 (shared/sector pool for non-invasive) + ₹1,500 (TrueHb at ANM) |
| **4. Offline NFC/QR Poshan Cards** | ₹15 passive NFC card per mother/child | Replaces failure-prone FRS & male-held mobile OTPs for THR/VHND proof | ~₹15 / family |
| **5. Panchayat LoRaWAN + Solar Relay** | Low-power long-range (5–10 km) packet relay + 20W solar bank at Gram Panchayat | Guarantees critical Red alerts & ledger hashes leave zero-cellular Satpura/Himalayan hamlets | ~₹8,000 / GP (shared across 4–6 AWCs) |

---

## 7. Smart Facility Mapping & Dynamic Care Allocation

Poshan Sanket 2.0 maintains a live **Geospatial Care Capability Graph** updated daily by ANMs/MOs/NRCs:

* **Mapped Nodes:** AWCs → Sub-Centres/HWCs → PHCs → CHCs → **NRCs (Nutrition Rehabilitation Centres)** → District Hospitals → **Mobile Medical Units (MMUs)** → **Local SHG Kitchens & Poshan Vatikas**.
* **Live Telemetry per Node:** Available NRC beds, paediatrician/MO on duty, RUTF / F-75 / F-100 / IFA / Zinc stock levels, oxygen/stabilization readiness, and **monsoon road passability**.
* **Allocation Logic:**
  1. Flagged **Red (SAM + Medical Complication / <6m Infant)** → Auto-matches nearest *open* NRC with bed + paediatrician; triggers 108/MMU transport + reserves bed for 24h.
  2. Flagged **Red (Uncomplicated SAM, passes appetite test)** → Allocates to local **CMAM home-care + SHG/Poshan Vatika energy-dense feed** with 72h ANM check.
  3. Flagged **Micronutrient / Goitre / Suspected Sickle Cell** → Routes to nearest HWC/PHC diagnostic lab day.
  4. **Fail-Safe:** If primary NRC is at 100% capacity or MO is absent, the router **immediately overflows** to the next capable facility *and* escalates same-day to the Block MO & District Clinical Lead.

---

## 8. Dual-Track Escalation Matrix (Clinical + Governance/Supply)

| Level | Track A: Clinical & Nutrition Escalation | Track B: Supply, Equipment & Anti-Corruption Escalation | Review Cadence |
| :--- | :--- | :--- | :--- |
| **L1: AWW + ASHA + Matru Samiti** | Sees named village cases; **Red = act today**, **Amber = visit <72h (0–5m) / <7d (6–23m)** | Logs broken BLE scale, THR shortfall, or road block; **48h** local swap from sector buffer | Daily worklist |
| **L2: ICDS Supervisor + ANM** | Escalates if **Red open >48h** or **Amber open >7d** or **unmatched child >14d** | Escalates if **RUTF/THR stockout >48h**, **scale fault >72h**, or **Lock 1–2 weight mismatch >5%** | Weekly |
| **L3: CDPO + Block MO** | Escalates if **any case open >30d**, **NRC full**, or **MO absent same-day** | Freezes disputed vendor escrow; deploys MMU for cut-off hamlets; triggers sector re-audit (`4-of-19` rule) | Fortnightly (Joint) |
| **L4: District Collector + Vigilance/Social Audit** | Reviews block capacity gaps (staff, beds, RUTF budget) | Investigates repeated ghost-attendance / contractor fraud; authorizes emergency block procurement | Monthly |
| **L5: State & Union (MoWCD / MoHFW)** | De-identified epidemiological trends, budget & policy shifts | Systemic supply-chain blacklisting & state-wide PFMS/e-RUPI rule updates | Quarterly |

---

## 9. The "Common Brain": DPDP-Compliant Federated Learning Network

> **Core Principle:** *"A mistake or hidden crisis discovered in one village automatically vaccinates every similar village across India against making the same error."*

* **How It Works (Zero Raw PII Leaves the District):**
  * Aligned with the **DPDP Act 2023 & Rules 2025** and **NDGFP 2022**, raw child/mother records stay encrypted inside district/state nodes.
  * Only **federated model gradients**, **anonymized error post-mortems**, and **intervention outcome vectors** travel to the **National Poshan Common Brain**.
* **Three Self-Healing Feedback Loops:**
  1. **False-Negative Post-Mortem Loop:** If a quarterly blinded audit finds that AWWs in Sector X missed wasting in *0–3 month infants* due to folded-knee length measurement, the Common Brain flags the exact error signature (`high variance in <3m length`) and triggers targeted infantometer calibration alerts in *all* sectors showing similar variance.
  2. **Regional Clinical Discovery Loop:** If Karahal (Sheopur) discovers that monsoon-month SAM spikes are preceded 3 weeks earlier by *waterborne diarrhea + zinc depletion*, that early-warning lead indicator is pushed to all monsoon-vulnerable tribal blocks *before* wasting occurs.
  3. **Meal-Plan Adherence Loop:** If mothers in Gujarat reject a soybean recipe due to taste/prep time (tracked via voice feedback), the AI Agent stops recommending it across the agro-climatic cluster and promotes high-acceptance alternatives (e.g., *chana-groundnut-til*).

---

## 10. Out-of-the-Box Field Playbook: Pulse Polio DNA + Gandhi ji's Gram Swaraj

Technology fails in the last mile without relentless human micro-execution. We fuse India's greatest public-health triumph (**Pulse Polio**) with **Gram Swaraj**:

### A. Pulse Polio Playbook Reimagined for Nutrition
1. **`P` & `X` Household Wall-Marking (Privacy-Safe):** During monthly sweeps, teams mark outer doorframes with chalk **strictly for household service status** (never diagnosing a child publicly!):
   * **`P` (Poshan-Covered):** All pregnant women & <5 children weighed, screened, and counselled this cycle.
   * **`X-L / X-M / X-H`:** Locked house (`X-L`), Migrated (`X-M`), or Hesitant/Refusal (`X-H`).
2. **"B-Team" Mop-Up Squads:** Dedicated youth/ASHA-supervisor catch-up teams revisit *only* `X` houses to convert every `X → P`.
3. **Monthly "Poshan Ravivar" Surge Booths:** Synchronized village-wide festival day (like Polio Sunday) at the AWC/school with live cooking demos, local folk songs, and same-day ANM screening—turning compliance into community celebration.
4. **Migrant "Transit-Booth" Passports:** Borrowing Polio's bus-stand/train-station booths, seasonal migrants leaving Nandurbar or Sheopur for sugarcane fields/brick kilns carry their **NFC Poshan Passport**, automatically alerting the *destination* AWC so continuity of care never breaks.
5. **Local Healer & Elder Alliance:** Enlisting tribal *Bhagats*, dais, and religious leaders as *Poshan Mitras* to dismantle taboos against colostrum and immediate newborn feeding.

### B. Gandhi ji's Gram Swaraj (Village Self-Reliance)
1. **Ann-Swaraj (Circular Village Nutrition Economy):** Instead of shipping industrial packaged mixes from state capitals (prone to pilferage & taste rejection), **e-RUPI / SHG escrow funds buy millets, pulses, groundnuts, and eggs directly from the village's own smallholders and Poshan Vatikas**. Nutrition money circulates inside the village!
2. **Poshan Jan Sunwai (Gram Sabha Social Audit):** Every month, the Panchayat displays a **visual Gram-Swaraj Nutrition Wall** showing anonymized counts (*"12 children recovered from SAM this month, 3 still need support, 100% SHG grain payments released"*)—empowering mothers and elders to hold the system accountable locally.
