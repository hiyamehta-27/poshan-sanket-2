-- Poshan Sanket 2.0 — Teammate 2 Database Schema
-- Compatible with SQLite (local demo) & PostgreSQL (production)

CREATE TABLE IF NOT EXISTS village_conditions (
    village_id TEXT PRIMARY KEY,
    village_name TEXT NOT NULL,
    block_name TEXT NOT NULL,
    district_name TEXT NOT NULL,
    state_name TEXT NOT NULL,
    cluster_type TEXT NOT NULL,
    latitude REAL NOT NULL DEFAULT 21.0,
    longitude REAL NOT NULL DEFAULT 78.0,

    -- Environmental, Agricultural & Historical Inputs for ML Model 1
    terrain TEXT NOT NULL,                  -- hill, forest, arid_plain, floodplain, peri_urban
    temperature_c REAL NOT NULL,
    rainfall_mm REAL NOT NULL,
    season_phase TEXT NOT NULL,             -- monsoon_lean, winter_harvest, summer_dry, peri_urban_year_round
    dominant_crops TEXT NOT NULL,           -- JSON list of seasonal crops
    soil_iodine_low INTEGER NOT NULL DEFAULT 0,
    water_fluoride_high INTEGER NOT NULL DEFAULT 0,
    water_arsenic_high INTEGER NOT NULL DEFAULT 0,
    past_diarrhea_rate REAL NOT NULL,       -- % under-5 in past 6 months
    past_anemia_rate REAL NOT NULL,         -- % under-5 anemia (NFHS-5/6 baseline)
    past_stunting_rate REAL NOT NULL,       -- % stunting baseline
    past_wasting_rate REAL NOT NULL,        -- % wasting baseline
    sickle_cell_endemic INTEGER NOT NULL DEFAULT 0,
    upf_exposure_high INTEGER NOT NULL DEFAULT 0,

    -- ML Model 1 Outputs (Village Benchmark)
    condition_score REAL NOT NULL,          -- 0 (worst) to 100 (best)
    risk_level TEXT NOT NULL,               -- CRITICAL, HIGH, MODERATE, STABLE
    benchmark_expected_whz REAL NOT NULL,   -- Expected village baseline WHZ
    benchmark_expected_haz REAL NOT NULL,   -- Expected village baseline HAZ
    benchmark_expected_hb REAL NOT NULL,    -- Expected village baseline Hb (g/dL)
    benchmark_protein_gap_g REAL NOT NULL,  -- Typical daily protein gap in cluster
    benchmark_iron_gap_mg REAL NOT NULL,    -- Typical daily bioavailable iron gap
    top_hidden_risks TEXT NOT NULL,         -- JSON list of top cluster disease risks
    benchmark_summary TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS local_foods (
    food_id TEXT PRIMARY KEY,
    food_name TEXT NOT NULL,
    local_names TEXT NOT NULL,              -- JSON map: hi, mr, gu
    category TEXT NOT NULL,                 -- millet, pulse, leafy_veg, oilseed, animal_source, dairy, fortified
    energy_kcal_100g REAL NOT NULL,         -- ICMR-NIN IFCT 2017 per 100g
    protein_g_100g REAL NOT NULL,
    iron_mg_100g REAL NOT NULL,
    calcium_mg_100g REAL NOT NULL,
    zinc_mg_100g REAL NOT NULL,
    vit_a_mcg_100g REAL NOT NULL,
    vit_c_mg_100g REAL NOT NULL,
    folate_mcg_100g REAL NOT NULL,
    est_cost_inr_100g REAL NOT NULL,
    household_serving TEXT NOT NULL,        -- e.g., "1 katori (30g raw)"
    serving_grams REAL NOT NULL,
    available_regions TEXT NOT NULL,        -- JSON list of village_ids / clusters
    shg_in_stock INTEGER NOT NULL DEFAULT 1,
    notes TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS child_assessments (
    assessment_id TEXT PRIMARY KEY,
    child_code TEXT NOT NULL,               -- De-identified / tokenized child ID (DPDP-safe)
    child_alias TEXT NOT NULL,              -- Display label for demo (e.g., "Baby Aarav (Satpura)")
    village_id TEXT NOT NULL,
    age_months INTEGER NOT NULL,
    sex TEXT NOT NULL,                      -- M or F
    weight_kg REAL NOT NULL,
    length_cm REAL NOT NULL,
    muac_cm REAL,
    hb_g_dl REAL NOT NULL,
    birth_weight_kg REAL NOT NULL,
    growth_velocity_g_mo REAL NOT NULL,     -- Weight gain g/month over last 2 visits

    -- Symptom Checklist
    oedema INTEGER NOT NULL DEFAULT 0,
    danger_signs INTEGER NOT NULL DEFAULT 0,
    pallor INTEGER NOT NULL DEFAULT 0,
    neck_swelling INTEGER NOT NULL DEFAULT 0,
    bowed_legs INTEGER NOT NULL DEFAULT 0,
    bitot_spots INTEGER NOT NULL DEFAULT 0,
    diarrhea_recent INTEGER NOT NULL DEFAULT 0,
    joint_pain INTEGER NOT NULL DEFAULT 0,
    appetite_poor INTEGER NOT NULL DEFAULT 0,
    upf_junk_food_high INTEGER NOT NULL DEFAULT 0,
    mother_under_19 INTEGER NOT NULL DEFAULT 0,

    -- Fixed WHO Rules Outputs
    whz REAL NOT NULL,
    haz REAL NOT NULL,
    waz REAL NOT NULL,
    who_plausible INTEGER NOT NULL DEFAULT 1,
    plausibility_note TEXT,
    rule_status TEXT NOT NULL,              -- RED, AMBER, WATCH, GREEN
    rule_trigger TEXT NOT NULL,

    -- ML Model 2 Outputs + Benchmark Comparison
    final_status TEXT NOT NULL,             -- RED, AMBER, WATCH, GREEN
    ml_risk_score REAL NOT NULL,            -- 0 to 100
    suspected_conditions TEXT NOT NULL,     -- JSON list (always "Needs MO Assessment", never diagnoses)
    top_3_reasons TEXT NOT NULL,            -- JSON list from TreeSHAP explainability
    benchmark_comparison TEXT NOT NULL,     -- JSON side-by-side vs village benchmark & WHO RDA

    -- Diet & Voice Output
    nutrient_gaps TEXT NOT NULL,            -- JSON: kcal, protein_g, iron_mg, zinc_mg, calcium_mg
    suggested_diet_plan TEXT NOT NULL,      -- JSON recipe & local crop list
    voice_scripts TEXT NOT NULL,            -- JSON: en, hi, mr, gu 30s scripts
    assessed_at TEXT NOT NULL,

    FOREIGN KEY (village_id) REFERENCES village_conditions(village_id)
);

CREATE TABLE IF NOT EXISTS federated_learning_logs (
    round_id INTEGER PRIMARY KEY AUTOINCREMENT,
    node_a_name TEXT NOT NULL,
    node_b_name TEXT NOT NULL,
    node_a_samples INTEGER NOT NULL,
    node_b_samples INTEGER NOT NULL,
    raw_pii_shared INTEGER NOT NULL DEFAULT 0,
    global_auc REAL NOT NULL,
    discovered_pattern TEXT NOT NULL,
    calibration_alert TEXT NOT NULL,
    weight_delta_summary TEXT NOT NULL,
    created_at TEXT NOT NULL
);

