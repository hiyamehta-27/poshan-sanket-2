"""
SQLite Database initialization & seeding for Teammate 2.
Creates village_conditions, local_foods, child_assessments, and federated_learning_logs.
"""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from ml.data.ifct_foods import LOCAL_FOODS_SEED
from ml.data.village_profiles_seed import VILLAGE_PROFILES_SEED, DEMO_CHILDREN_SEED
from backend.who_rules import evaluate_clinical_guardrails
from backend.ml_engine import predict_village_condition, predict_child_with_benchmark
from backend.diet_voice_agent import generate_diet_and_voice
from ml.models.federated_common_brain import run_federated_round

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "database" / "poshan_sanket_t2.db"
SCHEMA_PATH = ROOT_DIR / "database" / "t2_schema.sql"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_and_seed_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = get_conn()
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

    # Check if already seeded
    v_count = conn.execute("SELECT COUNT(*) FROM village_conditions").fetchone()[0]
    if v_count == 0:
        now = datetime.now(timezone.utc).isoformat()
        # 1. Seed local_foods (ICMR-NIN IFCT 2017)
        for f in LOCAL_FOODS_SEED:
            conn.execute(
                """
                INSERT INTO local_foods (
                    food_id, food_name, local_names, category, energy_kcal_100g, protein_g_100g,
                    iron_mg_100g, calcium_mg_100g, zinc_mg_100g, vit_a_mcg_100g, vit_c_mg_100g,
                    folate_mcg_100g, est_cost_inr_100g, household_serving, serving_grams,
                    available_regions, shg_in_stock, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f["food_id"], f["food_name"], json.dumps(f["local_names"]), f["category"],
                    f["energy_kcal_100g"], f["protein_g_100g"], f["iron_mg_100g"], f["calcium_mg_100g"],
                    f["zinc_mg_100g"], f["vit_a_mcg_100g"], f["vit_c_mg_100g"], f["folate_mcg_100g"],
                    f["est_cost_inr_100g"], f["household_serving"], f["serving_grams"],
                    json.dumps(f["available_regions"]), f["shg_in_stock"], f["notes"],
                ),
            )

        # 2. Seed village_conditions with ML Model 1 predictions
        villages_by_id = {}
        for v in VILLAGE_PROFILES_SEED:
            pred = predict_village_condition(v)
            row = {**v, **pred}
            villages_by_id[v["village_id"]] = row
            conn.execute(
                """
                INSERT INTO village_conditions (
                    village_id, village_name, block_name, district_name, state_name, cluster_type,
                    latitude, longitude,
                    terrain, temperature_c, rainfall_mm, season_phase, dominant_crops,
                    soil_iodine_low, water_fluoride_high, water_arsenic_high,
                    past_diarrhea_rate, past_anemia_rate, past_stunting_rate, past_wasting_rate,
                    sickle_cell_endemic, upf_exposure_high,
                    condition_score, risk_level, benchmark_expected_whz, benchmark_expected_haz,
                    benchmark_expected_hb, benchmark_protein_gap_g, benchmark_iron_gap_mg,
                    top_hidden_risks, benchmark_summary, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    v["village_id"], v["village_name"], v["block_name"], v["district_name"], v["state_name"],
                    v["cluster_type"], v["latitude"], v["longitude"],
                    v["terrain"], v["temperature_c"], v["rainfall_mm"], v["season_phase"],
                    json.dumps(v["dominant_crops"]), v["soil_iodine_low"], v["water_fluoride_high"],
                    v["water_arsenic_high"], v["past_diarrhea_rate"], v["past_anemia_rate"],
                    v["past_stunting_rate"], v["past_wasting_rate"], v["sickle_cell_endemic"],
                    v["upf_exposure_high"], pred["condition_score"], pred["risk_level"],
                    pred["benchmark_expected_whz"], pred["benchmark_expected_haz"], pred["benchmark_expected_hb"],
                    pred["benchmark_protein_gap_g"], pred["benchmark_iron_gap_mg"],
                    json.dumps(pred["top_hidden_risks"]), v["benchmark_summary"], now,
                ),
            )

        # 3. Seed demo child_assessments
        foods_all = [dict(r) for r in conn.execute("SELECT * FROM local_foods").fetchall()]
        for idx, ch in enumerate(DEMO_CHILDREN_SEED, start=1):
            v = villages_by_id[ch["village_id"]]
            who_out = evaluate_clinical_guardrails(ch)
            ml_out = predict_child_with_benchmark(ch, who_out, v)
            v_foods = [f for f in foods_all if ch["village_id"] in json.loads(f["available_regions"])]
            diet_out = generate_diet_and_voice(ch, {**who_out, **ml_out}, v, v_foods)

            aid = f"ASM-{idx:03d}"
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
                    aid, ch["child_code"], ch["child_alias"], ch["village_id"], ch["age_months"], ch["sex"],
                    ch["weight_kg"], ch["length_cm"], ch["muac_cm"], ch["hb_g_dl"], ch["birth_weight_kg"],
                    ch["growth_velocity_g_mo"], ch["oedema"], ch["danger_signs"], ch["pallor"],
                    ch["neck_swelling"], ch["bowed_legs"], ch["bitot_spots"], ch["diarrhea_recent"],
                    ch["joint_pain"], ch["appetite_poor"], ch["upf_junk_food_high"], ch["mother_under_19"],
                    who_out["whz"], who_out["haz"], who_out["waz"], who_out["who_plausible"],
                    who_out["plausibility_note"], who_out["rule_status"], who_out["rule_trigger"],
                    ml_out["final_status"], ml_out["ml_risk_score"], json.dumps(ml_out["suspected_conditions"]),
                    json.dumps(ml_out["top_3_reasons"]), json.dumps(ml_out["benchmark_comparison"]),
                    json.dumps(diet_out["nutrient_gaps"]), json.dumps(diet_out["suggested_diet_plan"]),
                    json.dumps(diet_out["voice_scripts"]), now,
                ),
            )

        # 4. Seed Round 1 of Common Brain Federated Learning
        fed = run_federated_round(round_num=1)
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
    conn.close()

