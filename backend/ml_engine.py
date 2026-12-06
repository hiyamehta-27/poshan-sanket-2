"""
ML Engine loading ML Model 1 (Village Condition & Benchmark) and
ML Model 2 (Child Risk & Benchmark Comparison with TreeSHAP explanations).
"""
import json
from pathlib import Path
import joblib
import numpy as np

from ml.models.train_models import (
    ARTIFACTS_DIR,
    TERRAIN_MAP,
    SEASON_LEAN_MAP,
    VILLAGE_FEATURE_NAMES,
    CHILD_FEATURE_NAMES,
    HUMAN_REASON_LABELS,
    train_and_save,
)


def _ensure_artifacts():
    if not (ARTIFACTS_DIR / "village_condition_model.pkl").exists():
        train_and_save()


_ensure_artifacts()
VILLAGE_MODELS = joblib.load(ARTIFACTS_DIR / "village_condition_model.pkl")
_CHILD_BUNDLE = joblib.load(ARTIFACTS_DIR / "child_risk_model.pkl")
CHILD_MODEL = _CHILD_BUNDLE["model"]
FEATURE_MEDIANS = _CHILD_BUNDLE["feature_medians"]
RISK_LABELS = {0: "GREEN", 1: "WATCH", 2: "AMBER", 3: "RED"}
RISK_RANK = {"GREEN": 0, "WATCH": 1, "AMBER": 2, "RED": 3}


def predict_village_condition(village: dict) -> dict:
    """
    Runs ML Model 1 on terrain, temperature, rainfall, agriculture/crops,
    soil/water toxicity, and past disease history.
    """
    crops = village["dominant_crops"]
    if isinstance(crops, str):
        crops = json.loads(crops)

    x = np.array([[
        TERRAIN_MAP.get(village["terrain"], 1),
        float(village["temperature_c"]),
        float(village["rainfall_mm"]),
        SEASON_LEAN_MAP.get(village["season_phase"], 0),
        float(len(crops)),
        int(village["soil_iodine_low"]),
        int(village["water_fluoride_high"]),
        int(village["water_arsenic_high"]),
        float(village["past_diarrhea_rate"]),
        float(village["past_anemia_rate"]),
        float(village["past_stunting_rate"]),
        float(village["past_wasting_rate"]),
        int(village["sickle_cell_endemic"]),
        int(village["upf_exposure_high"]),
    ]])

    cond_score = float(np.clip(VILLAGE_MODELS["condition_score"].predict(x)[0], 10.0, 96.0))
    exp_whz = float(np.clip(VILLAGE_MODELS["expected_whz"].predict(x)[0], -2.2, 1.0))
    exp_hb = float(np.clip(VILLAGE_MODELS["expected_hb"].predict(x)[0], 8.0, 12.0))
    prot_gap = float(np.clip(VILLAGE_MODELS["expected_protein_gap"].predict(x)[0], 1.0, 15.0))
    iron_gap = float(np.clip(VILLAGE_MODELS["expected_iron_gap"].predict(x)[0], 1.0, 10.0))

    # Expected HAZ estimate based on historical stunting
    exp_haz = round(-0.5 - (float(village["past_stunting_rate"]) / 30.0), 2)

    if cond_score < 42:
        risk_level = "CRITICAL"
    elif cond_score < 58:
        risk_level = "HIGH"
    elif cond_score < 74:
        risk_level = "MODERATE"
    else:
        risk_level = "STABLE"

    hidden_risks = []
    if int(village["sickle_cell_endemic"]):
        hidden_risks.append("Sickle-Cell Confounded Anemia (screen before heavy iron)")
    if int(village["soil_iodine_low"]):
        hidden_risks.append("Iodine Deficiency & Goitre (low soil iodine + brassicas)")
    if int(village["water_fluoride_high"]):
        hidden_risks.append("Groundwater Fluorosis (bone/stunting mimic)")
    if int(village["water_arsenic_high"]):
        hidden_risks.append("Groundwater Arsenic & Thiamine/Vit-A Deficit")
    if float(village["past_diarrhea_rate"]) >= 18.0 or float(village["rainfall_mm"]) >= 220.0:
        hidden_risks.append("Monsoon Diarrheal EED & Zinc Depletion")
    if int(village["upf_exposure_high"]):
        hidden_risks.append("Childhood Overweight & Sugary Snack Exposure")
    if prot_gap >= 6.0:
        hidden_risks.append(f"Community Protein Quality Gap (~{prot_gap:.1f}g/day)")
    if not hidden_risks:
        hidden_risks.append("Seasonal Micronutrient Watch")

    return {
        "condition_score": round(cond_score, 1),
        "risk_level": risk_level,
        "benchmark_expected_whz": round(exp_whz, 2),
        "benchmark_expected_haz": exp_haz,
        "benchmark_expected_hb": round(exp_hb, 1),
        "benchmark_protein_gap_g": round(prot_gap, 1),
        "benchmark_iron_gap_mg": round(iron_gap, 1),
        "top_hidden_risks": hidden_risks[:4],
    }


def predict_child_with_benchmark(child: dict, who_out: dict, village: dict) -> dict:
    """
    Runs ML Model 2 comparing child's current state against the Village Benchmark
    from ML Model 1, extracts Top 3 TreeSHAP reasons, and flags hidden conditions.
    """
    whz = who_out["whz"]
    haz = who_out["haz"]
    waz = who_out["waz"]
    hb = float(child["hb_g_dl"])
    exp_whz = float(village["benchmark_expected_whz"])
    exp_hb = float(village["benchmark_expected_hb"])
    whz_vs_village = round(whz - exp_whz, 2)
    hb_vs_village = round(hb - exp_hb, 2)

    x = np.array([[
        int(child["age_months"]),
        1 if str(child["sex"]).upper().startswith("M") else 0,
        whz,
        haz,
        waz,
        hb,
        float(child["birth_weight_kg"]),
        float(child["growth_velocity_g_mo"]),
        int(child.get("pallor", 0)),
        int(child.get("neck_swelling", 0)),
        int(child.get("bowed_legs", 0)),
        int(child.get("bitot_spots", 0)),
        int(child.get("diarrhea_recent", 0)),
        int(child.get("joint_pain", 0)),
        int(child.get("appetite_poor", 0)),
        int(child.get("upf_junk_food_high", 0)),
        int(child.get("mother_under_19", 0)),
        float(village["condition_score"]),
        whz_vs_village,
        hb_vs_village,
        int(village["soil_iodine_low"]),
        int(village["water_fluoride_high"]),
        int(village["sickle_cell_endemic"]),
        float(village["past_diarrhea_rate"]),
    ]])

    probs = CHILD_MODEL.predict_proba(x)[0]
    ml_class_idx = int(np.argmax(probs))
    ml_status = RISK_LABELS[ml_class_idx]
    # Weighted risk score 0-100
    ml_risk_score = round(float(probs[1] * 35 + probs[2] * 70 + probs[3] * 100), 1)

    # Rule-First Safety Guarantee: ML never downgrades a deterministic RED/AMBER guardrail!
    rule_status = who_out["rule_status"]
    final_status = rule_status if RISK_RANK[rule_status] >= RISK_RANK[ml_status] else ml_status

    # Per-feature local attribution (change in predicted risk score when feature is set to healthy/median baseline)
    base_risk = float(probs[1] * 0.35 + probs[2] * 0.70 + probs[3] * 1.0)
    healthy_ref = FEATURE_MEDIANS.copy()
    healthy_ref[2] = 0.0    # whz
    healthy_ref[3] = 0.0    # haz
    healthy_ref[4] = 0.0    # waz
    healthy_ref[5] = 11.5   # hb_g_dl
    healthy_ref[6] = 2.9    # birth_weight_kg
    healthy_ref[7] = 250.0  # growth_velocity_g_mo
    for sym_i in range(8, 17):
        healthy_ref[sym_i] = 0.0
    healthy_ref[18] = 0.0   # whz_vs_village
    healthy_ref[19] = 0.0   # hb_vs_village

    batch = np.repeat(x, len(CHILD_FEATURE_NAMES), axis=0)
    for idx in range(len(CHILD_FEATURE_NAMES)):
        batch[idx, idx] = healthy_ref[idx]
    batch_probs = CHILD_MODEL.predict_proba(batch)
    batch_risks = batch_probs[:, 1] * 0.35 + batch_probs[:, 2] * 0.70 + batch_probs[:, 3] * 1.0
    contribs = base_risk - batch_risks

    if final_status == "GREEN":
        top_indices = np.argsort(np.abs(contribs))[::-1][:3]
    else:
        pos_sorted = np.argsort(contribs)[::-1]
        top_indices = [int(i) for i in pos_sorted if contribs[i] > 0.005][:3]
        if len(top_indices) < 3:
            for i in np.argsort(np.abs(contribs))[::-1]:
                if int(i) not in top_indices:
                    top_indices.append(int(i))
                if len(top_indices) == 3:
                    break

    top_3_reasons = []
    for idx in top_indices:
        fname = CHILD_FEATURE_NAMES[int(idx)]
        label = HUMAN_REASON_LABELS.get(fname, fname)
        val = float(x[0][int(idx)])
        if fname == "whz":
            detail = f"{label} (WHZ: {val:+.2f} SD)"
        elif fname == "hb_g_dl":
            detail = f"{label} (Hb: {val:.1f} g/dL)"
        elif fname == "whz_vs_village":
            detail = f"{label} ({val:+.2f} SD vs village avg {exp_whz:+.2f})"
        elif fname == "hb_vs_village":
            detail = f"{label} ({val:+.1f} g/dL vs village avg {exp_hb:.1f})"
        elif fname == "growth_velocity_g_mo":
            detail = f"{label} ({val:.0f} g/month)"
        else:
            detail = label
        top_3_reasons.append(detail)

    # Suspected hidden conditions (never auto-diagnoses — always "Needs Assessment")
    suspected = []
    if whz < -3.0 or (child.get("muac_cm") and float(child["muac_cm"]) < 11.5):
        suspected.append("Severe Acute Malnutrition (SAM) — Needs MO Assessment & Appetite Test")
    elif whz < -2.0:
        suspected.append("Moderate Wasting (MAM) — Needs SHG Fortified Ration & 7-Day Check")

    if int(village["sickle_cell_endemic"]) and (hb < 9.5 or int(child.get("joint_pain", 0))) and int(child.get("pallor", 0)):
        suspected.append("Rule Out Sickle-Cell Trait before High-Dose Iron — Needs HWC Lab Screening")
    elif hb < 10.5:
        suspected.append("Suspected Iron-Deficiency Anemia — Needs Dietary Iron + Hb Re-Check")

    if int(child.get("neck_swelling", 0)) or (int(village["soil_iodine_low"]) and haz < -1.8):
        suspected.append("Suspected Iodine Deficiency / Goitre — Needs MO Thyroid & Salt Test")
    if int(child.get("bowed_legs", 0)) and int(village["water_fluoride_high"]):
        suspected.append("Suspected Groundwater Fluorosis / Vitamin-D Rickets — Needs Safe Water + Clinical Check")
    elif int(child.get("bowed_legs", 0)):
        suspected.append("Suspected Vitamin-D Deficiency / Rickets — Needs MO Assessment")
    if int(child.get("bitot_spots", 0)):
        suspected.append("Suspected Vitamin-A Deficiency (Bitot Spots) — Needs Vitamin-A Protocol")
    if int(child.get("diarrhea_recent", 0)):
        suspected.append("Diarrheal Zinc & Fluid Loss Risk — Needs ORS + 14-Day Zinc Protocol")
    if whz > 2.0 or (int(child.get("upf_junk_food_high", 0)) and whz > 1.0):
        suspected.append("Childhood Overweight / Junk-Food Risk — Needs Sugar Swap & HWC Growth Counselling")

    if not suspected:
        suspected.append("No acute hidden deficiency flagged — Maintain age-appropriate local diet")

    # Side-by-side comparison payload
    benchmark_comparison = {
        "metrics": [
            {
                "metric": "Weight-for-Height (WHZ)",
                "child_value": whz,
                "village_benchmark": exp_whz,
                "who_target": 0.0,
                "unit": "SD",
                "status_note": "Below village avg" if whz_vs_village < -0.3 else ("Above +2 SD" if whz > 2.0 else "On/above village norm"),
            },
            {
                "metric": "Height-for-Age (HAZ)",
                "child_value": haz,
                "village_benchmark": float(village["benchmark_expected_haz"]),
                "who_target": 0.0,
                "unit": "SD",
                "status_note": "Stunted (< -2 SD)" if haz < -2.0 else "Tracking near norm",
            },
            {
                "metric": "Hemoglobin (Hb)",
                "child_value": hb,
                "village_benchmark": exp_hb,
                "who_target": 11.0,
                "unit": "g/dL",
                "status_note": "Below village & WHO cutoff" if hb < 11.0 else "Healthy Hb",
            },
            {
                "metric": "Growth Speed",
                "child_value": float(child["growth_velocity_g_mo"]),
                "village_benchmark": 210.0 if int(child["age_months"]) >= 6 else 450.0,
                "who_target": 250.0 if int(child["age_months"]) >= 6 else 600.0,
                "unit": "g/mo",
                "status_note": "Slow gain" if float(child["growth_velocity_g_mo"]) < 150 else "Adequate gain",
            },
        ],
        "whz_vs_village": whz_vs_village,
        "hb_vs_village": hb_vs_village,
    }

    return {
        "final_status": final_status,
        "ml_status": ml_status,
        "ml_risk_score": ml_risk_score,
        "suspected_conditions": suspected,
        "top_3_reasons": top_3_reasons,
        "benchmark_comparison": benchmark_comparison,
    }
