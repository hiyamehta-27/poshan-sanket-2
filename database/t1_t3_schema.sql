-- Poshan Sanket 2.0 — Teammate 1 & Teammate 3 Schema

CREATE TABLE IF NOT EXISTS identity_vault (
    child_token TEXT PRIMARY KEY,
    source_system TEXT NOT NULL,           -- PoshanTracker, RCH_ANMOL, U_WIN, BirthReg
    hashed_health_id TEXT NOT NULL,        -- Salted HMAC-SHA256 (Aadhaar NEVER stored)
    display_alias TEXT NOT NULL,
    mother_name TEXT NOT NULL,
    dob TEXT NOT NULL,
    sex TEXT NOT NULL,
    village_id TEXT NOT NULL,
    mobile_masked TEXT NOT NULL,
    match_confidence REAL NOT NULL,        -- 100.0 exact, 60-95 fuzzy
    reconcile_status TEXT NOT NULL,        -- LINKED, NEEDS_SUPERVISOR_REVIEW, ENROLLED_NO_RECORD
    birth_handshake_days INTEGER NOT NULL DEFAULT 3,
    qr_passport_code TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS household_marks (
    house_id TEXT PRIMARY KEY,
    village_id TEXT NOT NULL,
    hamlet_name TEXT NOT NULL,
    family_label TEXT NOT NULL,
    children_u5 INTEGER NOT NULL,
    pregnant_women INTEGER NOT NULL,
    wall_status TEXT NOT NULL,             -- P, X-L, X-M, X-H
    b_team_assigned INTEGER NOT NULL DEFAULT 0,
    last_updated TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    viewer_role TEXT NOT NULL,
    viewer_name TEXT NOT NULL,
    action TEXT NOT NULL,
    child_token TEXT NOT NULL,
    purpose TEXT NOT NULL,
    viewed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS centres_and_facilities (
    centre_id TEXT PRIMARY KEY,
    village_id TEXT NOT NULL,
    centre_name TEXT NOT NULL,
    centre_type TEXT NOT NULL,             -- NITI_HUB, AWC, POSHAN_VATIKA, SHG_KITCHEN, HWC, PHC, NRC, MMU
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    services_offered TEXT NOT NULL,        -- JSON list of diseases/services handled
    available_beds INTEGER NOT NULL DEFAULT 0,
    total_beds INTEGER NOT NULL DEFAULT 0,
    mo_on_duty INTEGER NOT NULL DEFAULT 1,
    stock_status TEXT NOT NULL,            -- OK, LOW_RUTF, STOCKOUT_IFA
    road_passable INTEGER NOT NULL DEFAULT 1,
    notes TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cases (
    case_id TEXT PRIMARY KEY,
    child_token TEXT NOT NULL,
    child_alias TEXT NOT NULL,
    village_id TEXT NOT NULL,
    severity TEXT NOT NULL,                -- RED, AMBER, WATCH
    suspected_issue TEXT NOT NULL,
    assigned_centre_id TEXT NOT NULL,
    assigned_centre_name TEXT NOT NULL,
    allocation_reason TEXT NOT NULL,
    status TEXT NOT NULL,                  -- opened, acknowledged, visited, clinically_assessed, referred, follow_up_completed, closed
    escalation_level TEXT NOT NULL,        -- L1_AWW, L2_SUPERVISOR_ANM, L3_BLOCK_MO, L4_COLLECTOR
    hours_open INTEGER NOT NULL DEFAULT 4,
    sla_hours INTEGER NOT NULL DEFAULT 48,
    mo_assessment_note TEXT,
    followup_weight_kg REAL,
    closure_proof_verified INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS escrow_ledger (
    tx_id INTEGER PRIMARY KEY AUTOINCREMENT,
    village_id TEXT NOT NULL,
    shg_batch_qr TEXT NOT NULL,
    supplied_kg REAL NOT NULL,
    matru_samiti_kg REAL NOT NULL,
    beneficiary_count INTEGER NOT NULL,
    expected_kg REAL NOT NULL,
    mismatch_pct REAL NOT NULL,
    lock1_supply INTEGER NOT NULL,
    lock2_matru INTEGER NOT NULL,
    lock3_audit INTEGER NOT NULL,
    escrow_status TEXT NOT NULL,           -- RELEASED_ERUPI, FROZEN_VIGILANCE
    payout_inr REAL NOT NULL,
    prev_hash TEXT NOT NULL,
    entry_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS worker_incentives (
    incentive_id INTEGER PRIMARY KEY AUTOINCREMENT,
    village_id TEXT NOT NULL,
    aww_name TEXT NOT NULL,
    milestone_type TEXT NOT NULL,          -- BIRTH_HANDSHAKE, SLA_FOLLOWUP, SAM_RECOVERY, DATA_QUALITY
    amount_inr REAL NOT NULL,
    evidence_ref TEXT NOT NULL,
    status TEXT NOT NULL,                  -- APPROVED_DBT, PENDING_AUDIT
    created_at TEXT NOT NULL
);

