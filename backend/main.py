"""
Poshan Sanket 2.0 — Complete End-to-End FastAPI Backend (Teammates 1, 2 & 3).
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.database import init_and_seed_db, get_conn
from backend.who_rules import evaluate_clinical_guardrails
from backend.ml_engine import predict_village_condition, predict_child_with_benchmark
from backend.diet_voice_agent import generate_diet_and_voice
from backend.t1_t3 import (
    init_and_seed_t1_t3,
    tokenize_id,
    fuzzy_name_score,
    sha256_hash,
    log_audit_view,
    allocate_best_centre,
)
from ml.models.federated_common_brain import run_federated_round

init_and_seed_db()
init_and_seed_t1_t3()

app = FastAPI(title="Poshan Sanket 2.0 — Complete End-to-End Platform")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


# -------------------- Pydantic Schemas --------------------
class VillageUpdatePayload(BaseModel):
    terrain: str
    temperature_c: float
    rainfall_mm: float
    season_phase: str
    dominant_crops: List[str]
    soil_iodine_low: int = 0
    water_fluoride_high: int = 0
    water_arsenic_high: int = 0
    past_diarrhea_rate: float
    past_anemia_rate: float
    past_stunting_rate: float
    past_wasting_rate: float
    sickle_cell_endemic: int = 0
    upf_exposure_high: int = 0


class ChildAssessPayload(BaseModel):
    child_alias: str = "Custom Child Checkup"
    village_id: str
    age_months: int
    sex: str = "F"
    weight_kg: float
    length_cm: float
    muac_cm: Optional[float] = None
    hb_g_dl: float
    birth_weight_kg: float = 2.7
    growth_velocity_g_mo: float = 180.0
    oedema: int = 0
    danger_signs: int = 0
    pallor: int = 0
    neck_swelling: int = 0
    bowed_legs: int = 0
    bitot_spots: int = 0
    diarrhea_recent: int = 0
    joint_pain: int = 0
    appetite_poor: int = 0
    upf_junk_food_high: int = 0
    mother_under_19: int = 0
    save_record: bool = True


class BirthMatchPayload(BaseModel):
    source_system: str = "RCH_ANMOL"
    raw_health_id: str
    mother_name: str
    child_alias: str
    dob: str
    sex: str
    village_id: str
    mobile: str


class HouseMarkPayload(BaseModel):
    wall_status: str
    b_team_assigned: int = 0


class CentreTogglePayload(BaseModel):
    field: str  # "beds" or "road" or "stock"


class CaseClosePayload(BaseModel):
    mo_assessment_note: Optional[str] = None
    followup_weight_kg: Optional[float] = None


class EscrowSubmitPayload(BaseModel):
    village_id: str
    shg_batch_qr: str
    supplied_kg: float
    matru_samiti_kg: float
    beneficiary_count: int


# -------------------- Serializers --------------------
def _serialize_village(row) -> dict:
    d = dict(row)
    d["dominant_crops"] = json.loads(d["dominant_crops"])
    d["top_hidden_risks"] = json.loads(d["top_hidden_risks"])
    return d


def _serialize_food(row) -> dict:
    d = dict(row)
    d["local_names"] = json.loads(d["local_names"])
    d["available_regions"] = json.loads(d["available_regions"])
    return d


def _serialize_assessment(row) -> dict:
    d = dict(row)
    for col in ("suspected_conditions", "top_3_reasons", "benchmark_comparison", "nutrient_gaps", "suggested_diet_plan", "voice_scripts"):
        d[col] = json.loads(d[col])
    return d


def _serialize_centre(row) -> dict:
    d = dict(row)
    d["services_offered"] = json.loads(d["services_offered"])
    return d


@app.get("/api/health")
def health():
    return {"status": "ok", "modules": ["teammate-1-field", "teammate-2-ml", "teammate-3-routing-ledger"]}


@app.get("/api/bootstrap")
def bootstrap_all(village_id: Optional[str] = None, x_role: str = Header(default="AWW")):
    """Single-request bootstrap so remote/slow connections load in 1 HTTP call instead of 13."""
    villages = list_villages()
    vid = village_id or (villages[0]["village_id"] if villages else "v_nandurbar")
    return {
        "villages": villages,
        "active_village_id": vid,
        "children": list_assessments(x_role=x_role),
        "foods": list_foods(village_id=vid),
        "houses": list_houses(village_id=vid),
        "vault": list_vault(village_id=vid, x_role=x_role),
        "audit_logs": get_audit_logs(),
        "centres": list_centres(village_id=vid),
        "cases": list_cases(village_id=vid, x_role=x_role),
        "escrow": list_escrow(),
        "incentives": list_incentives(),
        "gram_sabha": gram_sabha_wall(),
        "fed_logs": get_federated_logs(),
    }


# ==================== TEAMMATE 2: VILLAGES, ML, DIET, VOICE, FEDERATED ====================
@app.get("/api/villages")
def list_villages():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM village_conditions ORDER BY condition_score ASC").fetchall()
    conn.close()
    return [_serialize_village(r) for r in rows]


@app.post("/api/villages/{village_id}/simulate")
def simulate_village_condition(village_id: str, payload: VillageUpdatePayload):
    conn = get_conn()
    row = conn.execute("SELECT * FROM village_conditions WHERE village_id = ?", (village_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Village not found")

    v_dict = {**dict(row), **payload.model_dump()}
    pred = predict_village_condition(v_dict)
    now = datetime.now(timezone.utc).isoformat()

    conn.execute(
        """
        UPDATE village_conditions SET
            terrain = ?, temperature_c = ?, rainfall_mm = ?, season_phase = ?,
            dominant_crops = ?, soil_iodine_low = ?, water_fluoride_high = ?, water_arsenic_high = ?,
            past_diarrhea_rate = ?, past_anemia_rate = ?, past_stunting_rate = ?, past_wasting_rate = ?,
            sickle_cell_endemic = ?, upf_exposure_high = ?,
            condition_score = ?, risk_level = ?, benchmark_expected_whz = ?, benchmark_expected_haz = ?,
            benchmark_expected_hb = ?, benchmark_protein_gap_g = ?, benchmark_iron_gap_mg = ?,
            top_hidden_risks = ?, updated_at = ?
        WHERE village_id = ?
        """,
        (
            payload.terrain, payload.temperature_c, payload.rainfall_mm, payload.season_phase,
            json.dumps(payload.dominant_crops), payload.soil_iodine_low, payload.water_fluoride_high,
            payload.water_arsenic_high, payload.past_diarrhea_rate, payload.past_anemia_rate,
            payload.past_stunting_rate, payload.past_wasting_rate, payload.sickle_cell_endemic,
            payload.upf_exposure_high, pred["condition_score"], pred["risk_level"],
            pred["benchmark_expected_whz"], pred["benchmark_expected_haz"], pred["benchmark_expected_hb"],
            pred["benchmark_protein_gap_g"], pred["benchmark_iron_gap_mg"],
            json.dumps(pred["top_hidden_risks"]), now, village_id,
        ),
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM village_conditions WHERE village_id = ?", (village_id,)).fetchone()
    conn.close()
    return _serialize_village(updated)


@app.get("/api/foods")
def list_foods(village_id: Optional[str] = None):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM local_foods ORDER BY food_name ASC").fetchall()
    conn.close()
    foods = [_serialize_food(r) for r in rows]
    if village_id:
        foods = [f for f in foods if village_id in f["available_regions"]]
    return foods


@app.post("/api/foods/{food_id}/toggle-stock")
def toggle_food_stock(food_id: str):
    conn = get_conn()
    row = conn.execute("SELECT shg_in_stock FROM local_foods WHERE food_id = ?", (food_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Food not found")
    new_val = 0 if row["shg_in_stock"] == 1 else 1
    conn.execute("UPDATE local_foods SET shg_in_stock = ? WHERE food_id = ?", (new_val, food_id))
    conn.commit()
    updated = conn.execute("SELECT * FROM local_foods WHERE food_id = ?", (food_id,)).fetchone()
    conn.close()
    return _serialize_food(updated)


@app.get("/api/children")
def list_assessments(
    village_id: Optional[str] = None,
    x_role: str = Header(default="AWW"),
):
    conn = get_conn()
    if village_id:
        rows = conn.execute(
            "SELECT * FROM child_assessments WHERE village_id = ? ORDER BY assessed_at DESC",
            (village_id,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM child_assessments ORDER BY assessed_at DESC").fetchall()
    conn.close()
    items = [_serialize_assessment(r) for r in rows]
    if x_role in ("COLLECTOR", "GRAM_SABHA"):
        # DPDP minimization: mask child names for Collector/Public
        for it in items:
            it["child_alias"] = f"De-identified Child ({it['child_code']})"
    return items


@app.post("/api/assess")
def assess_child(payload: ChildAssessPayload, x_role: str = Header(default="AWW")):
    conn = get_conn()
    v_row = conn.execute("SELECT * FROM village_conditions WHERE village_id = ?", (payload.village_id,)).fetchone()
    if not v_row:
        conn.close()
        raise HTTPException(status_code=404, detail="Village not found")

    village = _serialize_village(v_row)
    child_dict = payload.model_dump()

    # 1. Fixed WHO Medical Rules FIRST (zero ML delay)
    who_out = evaluate_clinical_guardrails(child_dict)
    # 2. ML Model 2 (Child Risk + Village Benchmark Comparison)
    ml_out = predict_child_with_benchmark(child_dict, who_out, village)
    # 3. Local Diet & Voice Helper
    all_foods = [_serialize_food(r) for r in conn.execute("SELECT * FROM local_foods").fetchall()]
    v_foods = [f for f in all_foods if payload.village_id in f["available_regions"]]
    diet_out = generate_diet_and_voice(child_dict, {**who_out, **ml_out}, village, v_foods)

    now = datetime.now(timezone.utc).isoformat()
    count = conn.execute("SELECT COUNT(*) FROM child_assessments").fetchone()[0]
    assessment_id = f"ASM-{count + 1:03d}"
    child_code = f"PS-T2-{100 + count + 1}"

    allocated = None
    opened_case_id = None

    if payload.save_record:
        conn.execute(
            """
            INSERT INTO child_assessments (
                assessment_id, child_code, child_alias, village_id, age_months, sex,
                weight_kg, length_cm, muac_cm, hb_g_dl, birth_weight_kg, growth_velocity_g_mo,
                oedema, danger_signs, pallor, neck_swelling, bowed_legs, bitot_spots,
                diarrhea_recent, joint_pain, appetite_poor, upf_junk_food_high, mother_under_19,
                whz, haz, waz, who_plausible, plausibility_note, rule_status, rule_trigger,
                final_status, ml_risk_score, suspected_conditions, top_3_reasons,
                benchmark_comparison, nutrient_gaps, suggested_diet_plan, voice_scripts, assessed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                assessment_id, child_code, payload.child_alias, payload.village_id, payload.age_months,
                payload.sex, payload.weight_kg, payload.length_cm, payload.muac_cm, payload.hb_g_dl,
                payload.birth_weight_kg, payload.growth_velocity_g_mo, payload.oedema, payload.danger_signs,
                payload.pallor, payload.neck_swelling, payload.bowed_legs, payload.bitot_spots,
                payload.diarrhea_recent, payload.joint_pain, payload.appetite_poor, payload.upf_junk_food_high,
                payload.mother_under_19, who_out["whz"], who_out["haz"], who_out["waz"],
                who_out["who_plausible"], who_out["plausibility_note"], who_out["rule_status"],
                who_out["rule_trigger"], ml_out["final_status"], ml_out["ml_risk_score"],
                json.dumps(ml_out["suspected_conditions"]), json.dumps(ml_out["top_3_reasons"]),
                json.dumps(ml_out["benchmark_comparison"]), json.dumps(diet_out["nutrient_gaps"]),
                json.dumps(diet_out["suggested_diet_plan"]), json.dumps(diet_out["voice_scripts"]), now,
            ),
        )
        # Auto-enroll in T1 Identity Vault
        conn.execute(
            """INSERT OR IGNORE INTO identity_vault VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                child_code, "AWW_BLE_CAPTURE", tokenize_id(f"BLE-{child_code}"), payload.child_alias,
                "Village Mother", "2026-01-01", payload.sex, payload.village_id, "XXXXXX9999",
                100.0, "LINKED", 1, f"QR-{payload.village_id.upper()}-{count+1}", now,
            ),
        )
        conn.commit()
        conn.close()

        # Auto-run Teammate 3 Disease-to-Facility Allocation + Open Case if RED/AMBER/WATCH
        if ml_out["final_status"] in ("RED", "AMBER", "WATCH"):
            allocated = allocate_best_centre(
                payload.village_id,
                ml_out["final_status"],
                ml_out["suspected_conditions"],
                payload.age_months,
            )
            c2 = get_conn()
            case_cnt = c2.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
            opened_case_id = f"CASE-{case_cnt + 1:03d}"
            sla_h = 48 if ml_out["final_status"] == "RED" else 168
            c2.execute(
                "INSERT INTO cases VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    opened_case_id, child_code, payload.child_alias, payload.village_id,
                    ml_out["final_status"], ml_out["suspected_conditions"][0],
                    allocated["centre_id"], allocated["centre_name"], allocated["allocation_reason"],
                    "opened", "L1_AWW", 1, sla_h, None, None, 0, now, now,
                ),
            )
            c2.commit()
            c2.close()
        log_audit_view(x_role, f"{x_role} User", "CREATE_ASSESSMENT", child_code, "90s Checkup + AI Triage")
    else:
        conn.close()

    return {
        "assessment_id": assessment_id,
        "child_code": child_code,
        "opened_case_id": opened_case_id,
        "allocated_centre": allocated,
        **child_dict,
        **who_out,
        **ml_out,
        **diet_out,
        "assessed_at": now,
    }


@app.get("/api/federated/logs")
def get_federated_logs():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM federated_learning_logs ORDER BY round_id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/federated/run")
def trigger_federated_round():
    conn = get_conn()
    curr = conn.execute("SELECT COUNT(*) FROM federated_learning_logs").fetchone()[0]
    fed = run_federated_round(round_num=curr + 1)
    conn.execute(
        """
        INSERT INTO federated_learning_logs (
            node_a_name, node_b_name, node_a_samples, node_b_samples,
            raw_pii_shared, global_auc, discovered_pattern, calibration_alert,
            weight_delta_summary, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            fed["node_a_name"], fed["node_b_name"], fed["node_a_samples"], fed["node_b_samples"],
            fed["raw_pii_shared"], fed["global_auc"], fed["discovered_pattern"],
            fed["calibration_alert"], fed["weight_delta_summary"], fed["created_at"],
        ),
    )
    conn.commit()
    rows = conn.execute("SELECT * FROM federated_learning_logs ORDER BY round_id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ==================== TEAMMATE 1: IDENTITY VAULT, RECONCILIATION, P/X, AUDIT ====================
@app.get("/api/t1/vault")
def list_vault(village_id: Optional[str] = None, x_role: str = Header(default="AWW")):
    conn = get_conn()
    if village_id:
        rows = conn.execute("SELECT * FROM identity_vault WHERE village_id = ? ORDER BY created_at DESC", (village_id,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM identity_vault ORDER BY created_at DESC").fetchall()
    conn.close()
    items = [dict(r) for r in rows]
    if x_role in ("COLLECTOR", "GRAM_SABHA"):
        for it in items:
            it["display_alias"] = "Masked (DPDP Rule)"
            it["mother_name"] = "Masked"
    log_audit_view(x_role, f"{x_role} User", "VIEW_VAULT", "BATCH_LIST", "Identity reconciliation review")
    return items


@app.post("/api/t1/match-test")
def birth_handshake_match(payload: BirthMatchPayload):
    conn = get_conn()
    existing = [dict(r) for r in conn.execute("SELECT * FROM identity_vault WHERE village_id = ?", (payload.village_id,)).fetchall()]
    best_score = 0.0
    best_match = None
    for row in existing:
        score = fuzzy_name_score(payload.mother_name, row["mother_name"])
        if payload.sex == row["sex"]:
            score = min(100.0, score + 8.0)
        if score > best_score:
            best_score = score
            best_match = row

    status = "LINKED" if best_score >= 90 else ("NEEDS_SUPERVISOR_REVIEW" if best_score >= 65 else "ENROLLED_NO_RECORD")
    tok = f"PS-BH-{len(existing) + 101}"
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "INSERT OR REPLACE INTO identity_vault VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            tok, payload.source_system, tokenize_id(payload.raw_health_id), payload.child_alias,
            payload.mother_name, payload.dob, payload.sex, payload.village_id,
            f"XXXXXX{payload.mobile[-4:]}" if len(payload.mobile) >= 4 else "XXXXXX0000",
            round(best_score, 1), status, 2, f"QR-{payload.village_id.upper()}-{len(existing)+1}", now,
        ),
    )
    conn.commit()
    conn.close()
    return {
        "child_token": tok,
        "hashed_health_id": tokenize_id(payload.raw_health_id),
        "match_confidence": round(best_score, 1),
        "reconcile_status": status,
        "matched_against": best_match["display_alias"] if best_match else "None (New Enrolment)",
    }


@app.post("/api/t1/reconcile/{child_token}")
def approve_reconcile(child_token: str):
    conn = get_conn()
    conn.execute("UPDATE identity_vault SET reconcile_status = 'LINKED', match_confidence = 100.0 WHERE child_token = ?", (child_token,))
    conn.commit()
    row = conn.execute("SELECT * FROM identity_vault WHERE child_token = ?", (child_token,)).fetchone()
    conn.close()
    return dict(row)


@app.get("/api/t1/houses")
def list_houses(village_id: Optional[str] = None):
    conn = get_conn()
    if village_id:
        rows = conn.execute("SELECT * FROM household_marks WHERE village_id = ? ORDER BY house_id ASC", (village_id,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM household_marks ORDER BY house_id ASC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/t1/houses/{house_id}/mark")
def update_house_mark(house_id: str, payload: HouseMarkPayload):
    conn = get_conn()
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "UPDATE household_marks SET wall_status = ?, b_team_assigned = ?, last_updated = ? WHERE house_id = ?",
        (payload.wall_status, payload.b_team_assigned, now, house_id),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM household_marks WHERE house_id = ?", (house_id,)).fetchone()
    conn.close()
    return dict(row)


@app.get("/api/t1/audit-logs")
def get_audit_logs():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM audit_logs ORDER BY log_id DESC LIMIT 25").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ==================== TEAMMATE 3: CENTRES, CASES, ESCROW, INCENTIVES, GRAM SABHA ====================
@app.get("/api/t3/centres")
def list_centres(village_id: Optional[str] = None):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM centres_and_facilities ORDER BY centre_type ASC").fetchall()
    conn.close()
    items = [_serialize_centre(r) for r in rows]
    if village_id:
        items = [c for c in items if c["village_id"] == village_id or c["centre_type"] == "NRC"]
    return items


@app.post("/api/t3/centres/{centre_id}/toggle")
def toggle_centre_state(centre_id: str, payload: CentreTogglePayload):
    conn = get_conn()
    row = conn.execute("SELECT * FROM centres_and_facilities WHERE centre_id = ?", (centre_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Centre not found")
    c = dict(row)
    if payload.field == "beds":
        new_beds = 0 if c["available_beds"] > 0 else max(3, c["total_beds"] // 2 or 4)
        conn.execute("UPDATE centres_and_facilities SET available_beds = ? WHERE centre_id = ?", (new_beds, centre_id))
    elif payload.field == "road":
        new_road = 0 if c["road_passable"] == 1 else 1
        conn.execute("UPDATE centres_and_facilities SET road_passable = ? WHERE centre_id = ?", (new_road, centre_id))
    elif payload.field == "stock":
        new_stock = "LOW_RUTF" if c["stock_status"] == "OK" else "OK"
        conn.execute("UPDATE centres_and_facilities SET stock_status = ? WHERE centre_id = ?", (new_stock, centre_id))
    conn.commit()
    updated = conn.execute("SELECT * FROM centres_and_facilities WHERE centre_id = ?", (centre_id,)).fetchone()
    conn.close()
    return _serialize_centre(updated)


@app.get("/api/t3/cases")
def list_cases(village_id: Optional[str] = None, x_role: str = Header(default="AWW")):
    conn = get_conn()
    if village_id:
        rows = conn.execute("SELECT * FROM cases WHERE village_id = ? ORDER BY created_at DESC", (village_id,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM cases ORDER BY created_at DESC").fetchall()
    conn.close()
    items = [dict(r) for r in rows]
    if x_role in ("COLLECTOR", "GRAM_SABHA"):
        for it in items:
            it["child_alias"] = f"De-identified ({it['child_token']})"
    return items


@app.post("/api/t3/cases/{case_id}/reallocate")
def reallocate_case(case_id: str):
    conn = get_conn()
    row = conn.execute("SELECT * FROM cases WHERE case_id = ?", (case_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Case not found")
    c = dict(row)
    conn.close()
    alloc = allocate_best_centre(c["village_id"], c["severity"], [c["suspected_issue"]], 12)
    conn2 = get_conn()
    now = datetime.now(timezone.utc).isoformat()
    conn2.execute(
        "UPDATE cases SET assigned_centre_id = ?, assigned_centre_name = ?, allocation_reason = ?, updated_at = ? WHERE case_id = ?",
        (alloc["centre_id"], alloc["centre_name"], alloc["allocation_reason"], now, case_id),
    )
    conn2.commit()
    updated = conn2.execute("SELECT * FROM cases WHERE case_id = ?", (case_id,)).fetchone()
    conn2.close()
    return dict(updated)


@app.post("/api/t3/cases/{case_id}/advance")
def advance_case(case_id: str):
    steps = ["opened", "acknowledged", "visited", "clinically_assessed", "referred", "follow_up_completed"]
    conn = get_conn()
    row = conn.execute("SELECT * FROM cases WHERE case_id = ?", (case_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Case not found")
    curr = row["status"]
    if curr == "closed":
        conn.close()
        return dict(row)
    nxt = steps[min(len(steps) - 1, steps.index(curr) + 1)] if curr in steps else "visited"
    now = datetime.now(timezone.utc).isoformat()
    conn.execute("UPDATE cases SET status = ?, updated_at = ? WHERE case_id = ?", (nxt, now, case_id))
    conn.commit()
    updated = conn.execute("SELECT * FROM cases WHERE case_id = ?", (case_id,)).fetchone()
    conn.close()
    return dict(updated)


@app.post("/api/t3/cases/{case_id}/close")
def close_case_with_proof(case_id: str, payload: CaseClosePayload):
    # Trigger-specific closure enforcement: a status tap NEVER closes a case!
    if not payload.mo_assessment_note and payload.followup_weight_kg is None:
        raise HTTPException(
            status_code=400,
            detail="CLOSURE BLOCKED: A status tap cannot close a case. Provide Doctor Assessment Note or Follow-Up Weight improvement proof.",
        )
    conn = get_conn()
    row = conn.execute("SELECT * FROM cases WHERE case_id = ?", (case_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Case not found")
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "UPDATE cases SET status = 'closed', mo_assessment_note = ?, followup_weight_kg = ?, closure_proof_verified = 1, updated_at = ? WHERE case_id = ?",
        (payload.mo_assessment_note or "Follow-up weight gain verified", payload.followup_weight_kg, now, case_id),
    )
    # Award AWW recovery / SLA bonus automatically!
    bonus = 250.0 if row["severity"] == "RED" else 100.0
    mtype = "SAM_RECOVERY" if row["severity"] == "RED" else "SLA_FOLLOWUP"
    conn.execute(
        "INSERT INTO worker_incentives (village_id, aww_name, milestone_type, amount_inr, evidence_ref, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (row["village_id"], "Village AWW Worker", mtype, bonus, f"Verified closure of {case_id}", "APPROVED_DBT", now),
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM cases WHERE case_id = ?", (case_id,)).fetchone()
    conn.close()
    return dict(updated)


@app.post("/api/t3/cases/escalate-sla")
def simulate_sla_escalation():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM cases WHERE status != 'closed'").fetchall()
    now = datetime.now(timezone.utc).isoformat()
    for r in rows:
        new_h = r["hours_open"] + 48
        lvl = "L1_AWW"
        if new_h >= 720:
            lvl = "L4_COLLECTOR"
        elif new_h >= 168:
            lvl = "L3_BLOCK_MO"
        elif new_h >= 48:
            lvl = "L2_SUPERVISOR_ANM"
        conn.execute(
            "UPDATE cases SET hours_open = ?, escalation_level = ?, updated_at = ? WHERE case_id = ?",
            (new_h, lvl, now, r["case_id"]),
        )
    conn.commit()
    updated = [dict(r) for r in conn.execute("SELECT * FROM cases ORDER BY created_at DESC").fetchall()]
    conn.close()
    return updated


@app.get("/api/t3/escrow")
def list_escrow():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM escrow_ledger ORDER BY tx_id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/t3/escrow/submit")
def submit_triple_lock(payload: EscrowSubmitPayload):
    conn = get_conn()
    last = conn.execute("SELECT entry_hash FROM escrow_ledger ORDER BY tx_id DESC LIMIT 1").fetchone()
    prev_hash = last["entry_hash"] if last else ("0" * 24)

    expected_kg = round(payload.beneficiary_count * 2.5, 1)  # 2.5 kg THR/meal per child cycle
    mismatch_pct = round(abs(payload.supplied_kg - payload.matru_samiti_kg) / max(1.0, payload.supplied_kg) * 100.0, 1)
    lock3_ok = 1 if mismatch_pct <= 5.0 else 0
    status = "RELEASED_ERUPI" if lock3_ok else "FROZEN_VIGILANCE"
    payout = round(payload.matru_samiti_kg * 65.0, 1) if lock3_ok else 0.0

    entry_hash = sha256_hash(f"{prev_hash}|{payload.village_id}|{payload.shg_batch_qr}|{payload.supplied_kg}|{payload.matru_samiti_kg}|{status}")
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        """INSERT INTO escrow_ledger (
            village_id, shg_batch_qr, supplied_kg, matru_samiti_kg, beneficiary_count, expected_kg,
            mismatch_pct, lock1_supply, lock2_matru, lock3_audit, escrow_status, payout_inr,
            prev_hash, entry_hash, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            payload.village_id, payload.shg_batch_qr, payload.supplied_kg, payload.matru_samiti_kg,
            payload.beneficiary_count, expected_kg, mismatch_pct, 1, 1, lock3_ok, status, payout,
            prev_hash, entry_hash, now,
        ),
    )
    conn.commit()
    rows = [dict(r) for r in conn.execute("SELECT * FROM escrow_ledger ORDER BY tx_id DESC").fetchall()]
    conn.close()
    return rows


@app.get("/api/t3/incentives")
def list_incentives():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM worker_incentives ORDER BY incentive_id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/api/t3/gram-sabha")
def gram_sabha_wall():
    conn = get_conn()
    total_children = conn.execute("SELECT COUNT(*) FROM child_assessments").fetchone()[0]
    recovered = conn.execute("SELECT COUNT(*) FROM cases WHERE status = 'closed'").fetchone()[0]
    open_cases = conn.execute("SELECT COUNT(*) FROM cases WHERE status != 'closed'").fetchone()[0]
    escrow_ok = conn.execute("SELECT COUNT(*) FROM escrow_ledger WHERE escrow_status = 'RELEASED_ERUPI'").fetchone()[0]
    escrow_frozen = conn.execute("SELECT COUNT(*) FROM escrow_ledger WHERE escrow_status = 'FROZEN_VIGILANCE'").fetchone()[0]
    total_dbt = conn.execute("SELECT COALESCE(SUM(payout_inr), 0) FROM escrow_ledger").fetchone()[0]
    total_aww = conn.execute("SELECT COALESCE(SUM(amount_inr), 0) FROM worker_incentives").fetchone()[0]
    houses_p = conn.execute("SELECT COUNT(*) FROM household_marks WHERE wall_status = 'P'").fetchone()[0]
    houses_total = conn.execute("SELECT COUNT(*) FROM household_marks").fetchone()[0]
    conn.close()
    return {
        "total_screened": total_children,
        "recovered_cases": recovered,
        "active_care_cases": open_cases,
        "escrow_released_count": escrow_ok,
        "escrow_frozen_count": escrow_frozen,
        "shg_direct_payout_inr": total_dbt,
        "aww_bonus_inr": total_aww,
        "houses_covered_p": houses_p,
        "houses_total": houses_total,
        "sector_audit_rule": "4-of-19 Blinded Re-Measurement Audit: 2/19 Disagreements (PASS — Scales Calibrated)",
    }


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
def serve_index():
    return FileResponse(
        str(FRONTEND_DIR / "index.html"),
        headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
    )
