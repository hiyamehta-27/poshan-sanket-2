"""
Trains ML Model 1 (Village Condition & Benchmark Model) and
ML Model 2 (Child Risk & Village-Benchmark Comparison Model) using LightGBM.
Uses LightGBM's built-in TreeSHAP (pred_contrib=True) for plain-English Top-3 explanations.
"""
from pathlib import Path
import json
import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier

ARTIFACTS_DIR = Path(__file__).resolve().parent.parent / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

TERRAIN_MAP = {
    "peri_urban": 0,
    "arid_plain": 1,
    "floodplain": 2,
    "forest": 3,
    "hill": 4,
}

SEASON_LEAN_MAP = {
    "peri_urban_year_round": 0,
    "winter_harvest": 0,
    "summer_dry": 1,
    "monsoon_lean": 1,
}

VILLAGE_FEATURE_NAMES = [
    "terrain_code",
    "temperature_c",
    "rainfall_mm",
    "lean_season",
    "crop_diversity",
    "soil_iodine_low",
    "water_fluoride_high",
    "water_arsenic_high",
    "past_diarrhea_rate",
    "past_anemia_rate",
    "past_stunting_rate",
    "past_wasting_rate",
    "sickle_cell_endemic",
    "upf_exposure_high",
]

CHILD_FEATURE_NAMES = [
    "age_months",
    "sex_m",
    "whz",
    "haz",
    "waz",
    "hb_g_dl",
    "birth_weight_kg",
    "growth_velocity_g_mo",
    "pallor",
    "neck_swelling",
    "bowed_legs",
    "bitot_spots",
    "diarrhea_recent",
    "joint_pain",
    "appetite_poor",
    "upf_junk_food_high",
    "mother_under_19",
    # Benchmark features from ML Model 1
    "village_condition_score",
    "whz_vs_village",
    "hb_vs_village",
    "soil_iodine_low",
    "water_fluoride_high",
    "sickle_cell_endemic",
    "past_diarrhea_rate",
]

HUMAN_REASON_LABELS = {
    "age_months": "Infant age vulnerability window",
    "sex_m": "Sex-specific growth reference",
    "whz": "Low weight-for-height (acute wasting risk)",
    "haz": "Low height-for-age (chronic stunting risk)",
    "waz": "Low weight-for-age (underweight)",
    "hb_g_dl": "Low blood hemoglobin (anemia indicator)",
    "birth_weight_kg": "Low birth weight (<2.5 kg history)",
    "growth_velocity_g_mo": "Slow monthly weight gain",
    "pallor": "Visible pallor (pale palms/eyelids)",
    "neck_swelling": "Neck fullness/swelling (thyroid check needed)",
    "bowed_legs": "Bowed legs (Vitamin D / fluoride bone check)",
    "bitot_spots": "Eye dryness/Bitot spots (Vitamin A deficit)",
    "diarrhea_recent": "Recent diarrhea (zinc & fluid loss)",
    "joint_pain": "Joint pain with pallor (Sickle-Cell check needed)",
    "appetite_poor": "Poor appetite (needs medical check)",
    "upf_junk_food_high": "High packaged/sugary snack intake",
    "mother_under_19": "Young mother (<19 yrs) watch priority",
    "village_condition_score": "High-vulnerability village environment",
    "whz_vs_village": "Child weight lagging behind village seasonal benchmark",
    "hb_vs_village": "Child hemoglobin lower than village benchmark",
    "soil_iodine_low": "Village soil low in natural iodine",
    "water_fluoride_high": "Village groundwater high in fluoride",
    "sickle_cell_endemic": "Village is in Sickle-Cell endemic belt",
    "past_diarrhea_rate": "High recent diarrhea trend in village",
}


def generate_village_training_data(n: int = 2400, seed: int = 42):
    rng = np.random.default_rng(seed)
    terrain_code = rng.integers(0, 5, size=n)
    temperature_c = rng.uniform(6.0, 44.0, size=n)
    rainfall_mm = rng.uniform(20.0, 420.0, size=n)
    lean_season = rng.integers(0, 2, size=n)
    crop_diversity = rng.integers(2, 7, size=n)
    soil_iodine_low = (terrain_code == 4) & (rng.random(n) < 0.6)
    water_fluoride_high = (terrain_code == 1) & (rng.random(n) < 0.55)
    water_arsenic_high = (terrain_code == 2) & (rng.random(n) < 0.5)
    past_diarrhea_rate = np.clip(
        8.0 + 0.04 * rainfall_mm + 6.0 * lean_season + rng.normal(0, 4.0, n), 3.0, 45.0
    )
    past_anemia_rate = np.clip(
        35.0 + 6.0 * (terrain_code >= 3) + 0.4 * past_diarrhea_rate + rng.normal(0, 7.0, n), 20.0, 90.0
    )
    past_stunting_rate = np.clip(
        18.0 + 5.5 * terrain_code + 7.0 * lean_season + rng.normal(0, 6.0, n), 10.0, 65.0
    )
    past_wasting_rate = np.clip(
        10.0 + 0.35 * past_diarrhea_rate + 4.0 * lean_season + rng.normal(0, 4.5, n), 5.0, 40.0
    )
    sickle_cell_endemic = ((terrain_code >= 3) & (rng.random(n) < 0.55)).astype(int)
    upf_exposure_high = ((terrain_code == 0) & (rng.random(n) < 0.75)).astype(int)

    X = np.column_stack([
        terrain_code,
        temperature_c,
        rainfall_mm,
        lean_season,
        crop_diversity,
        soil_iodine_low.astype(int),
        water_fluoride_high.astype(int),
        water_arsenic_high.astype(int),
        past_diarrhea_rate,
        past_anemia_rate,
        past_stunting_rate,
        past_wasting_rate,
        sickle_cell_endemic,
        upf_exposure_high,
    ])

    # Ground-truth epidemiological formulas + realistic noise
    heat_or_cold_stress = np.where((temperature_c > 36) | (temperature_c < 12), 6.0, 0.0)
    condition_score = np.clip(
        92.0
        - 0.45 * past_stunting_rate
        - 0.65 * past_wasting_rate
        - 0.28 * past_anemia_rate
        - 0.35 * past_diarrhea_rate
        - 5.0 * lean_season
        - 4.0 * soil_iodine_low
        - 4.5 * water_fluoride_high
        - 4.5 * water_arsenic_high
        - heat_or_cold_stress
        + 1.8 * crop_diversity
        + rng.normal(0, 2.0, n),
        12.0,
        96.0,
    )
    expected_whz = np.clip(
        0.2 - 0.032 * past_wasting_rate - 0.15 * lean_season + 0.35 * upf_exposure_high + rng.normal(0, 0.12, n),
        -1.9,
        0.8,
    )
    expected_hb = np.clip(
        11.9 - 0.032 * past_anemia_rate - 0.3 * sickle_cell_endemic + rng.normal(0, 0.15, n),
        8.3,
        11.6,
    )
    expected_protein_gap = np.clip(
        2.0 + 0.14 * past_stunting_rate + 1.8 * lean_season - 0.45 * crop_diversity + rng.normal(0, 0.6, n),
        1.5,
        14.0,
    )
    expected_iron_gap = np.clip(
        1.5 + 0.075 * past_anemia_rate + 0.05 * past_diarrhea_rate + rng.normal(0, 0.4, n),
        1.0,
        9.5,
    )

    return X, {
        "condition_score": condition_score,
        "expected_whz": expected_whz,
        "expected_hb": expected_hb,
        "expected_protein_gap": expected_protein_gap,
        "expected_iron_gap": expected_iron_gap,
    }


def generate_child_training_data(n: int = 4500, seed: int = 108):
    rng = np.random.default_rng(seed)
    age_months = rng.integers(0, 24, size=n)
    sex_m = rng.integers(0, 2, size=n)
    whz = np.clip(rng.normal(-0.85, 1.35, n), -4.5, 3.8)
    haz = np.clip(rng.normal(-1.1, 1.25, n), -4.5, 2.5)
    waz = np.clip(0.55 * whz + 0.45 * haz + rng.normal(0, 0.35, n), -4.5, 3.2)
    hb_g_dl = np.clip(rng.normal(10.0, 1.45, n), 5.5, 13.5)
    birth_weight_kg = np.clip(rng.normal(2.65, 0.42, n), 1.4, 4.0)
    growth_velocity = np.clip(260.0 + 55.0 * whz + rng.normal(0, 65.0, n), -40.0, 520.0)

    pallor = ((hb_g_dl < 10.0) & (rng.random(n) < 0.78)).astype(int)
    soil_iodine_low = (rng.random(n) < 0.2).astype(int)
    water_fluoride_high = (rng.random(n) < 0.2).astype(int)
    sickle_cell_endemic = (rng.random(n) < 0.25).astype(int)
    past_diarrhea_rate = rng.uniform(5.0, 35.0, size=n)

    neck_swelling = ((soil_iodine_low == 1) & (rng.random(n) < 0.3)).astype(int)
    bowed_legs = (((water_fluoride_high == 1) | (haz < -2.2)) & (rng.random(n) < 0.25)).astype(int)
    bitot_spots = ((whz < -1.5) & (rng.random(n) < 0.16)).astype(int)
    diarrhea_recent = (rng.random(n) < (past_diarrhea_rate / 100.0 + 0.1)).astype(int)
    joint_pain = ((sickle_cell_endemic == 1) & (hb_g_dl < 9.5) & (rng.random(n) < 0.45)).astype(int)
    appetite_poor = ((whz < -2.0) & (rng.random(n) < 0.4)).astype(int)
    upf_junk_food_high = ((whz > 1.3) & (rng.random(n) < 0.7)).astype(int)
    mother_under_19 = (rng.random(n) < 0.12).astype(int)

    village_condition_score = np.clip(rng.uniform(28.0, 88.0, n), 15.0, 95.0)
    village_exp_whz = np.clip(-1.8 + 0.022 * village_condition_score, -1.6, 0.4)
    village_exp_hb = np.clip(8.5 + 0.03 * village_condition_score, 8.8, 11.4)

    whz_vs_village = whz - village_exp_whz
    hb_vs_village = hb_g_dl - village_exp_hb

    X = np.column_stack([
        age_months,
        sex_m,
        whz,
        haz,
        waz,
        hb_g_dl,
        birth_weight_kg,
        growth_velocity,
        pallor,
        neck_swelling,
        bowed_legs,
        bitot_spots,
        diarrhea_recent,
        joint_pain,
        appetite_poor,
        upf_junk_food_high,
        mother_under_19,
        village_condition_score,
        whz_vs_village,
        hb_vs_village,
        soil_iodine_low,
        water_fluoride_high,
        sickle_cell_endemic,
        past_diarrhea_rate,
    ])

    # Target risk tiers: 0=GREEN, 1=WATCH, 2=AMBER, 3=RED
    y = np.zeros(n, dtype=int)
    watch_mask = (
        (mother_under_19 == 1)
        | (hb_g_dl < 10.5)
        | (whz > 2.0)
        | (upf_junk_food_high == 1)
        | (diarrhea_recent == 1)
        | (whz_vs_village < -0.6)
    )
    amber_mask = (
        ((whz < -2.0) & (whz >= -3.0))
        | ((waz < -2.0) & (waz >= -3.0))
        | (birth_weight_kg < 2.5)
        | (hb_g_dl < 9.0)
        | (neck_swelling == 1)
        | (bowed_legs == 1)
        | (bitot_spots == 1)
        | (growth_velocity < 110.0)
    )
    red_mask = (
        (whz < -3.0)
        | (waz < -3.0)
        | (hb_g_dl < 7.0)
        | ((age_months < 6) & (whz < -2.6) & (appetite_poor == 1))
        | ((whz < -2.5) & (appetite_poor == 1))
    )

    y[watch_mask] = 1
    y[amber_mask] = 2
    y[red_mask] = 3
    return X, y


def train_and_save():
    print("Training ML Model 1 (Village Condition & Benchmark)...")
    Xv, yv_dict = generate_village_training_data()
    village_models = {}
    for target_name, y_vec in yv_dict.items():
        reg = HistGradientBoostingRegressor(
            max_iter=120,
            learning_rate=0.06,
            max_leaf_nodes=23,
            random_state=42,
        )
        reg.fit(Xv, y_vec)
        village_models[target_name] = reg

    joblib.dump(village_models, ARTIFACTS_DIR / "village_condition_model.pkl")

    print("Training ML Model 2 (Child Risk & Benchmark Comparison)...")
    Xc, yc = generate_child_training_data()
    clf = HistGradientBoostingClassifier(
        max_iter=160,
        learning_rate=0.06,
        max_leaf_nodes=31,
        class_weight="balanced",
        random_state=42,
    )
    clf.fit(Xc, yc)
    joblib.dump({"model": clf, "feature_medians": np.median(Xc, axis=0)}, ARTIFACTS_DIR / "child_risk_model.pkl")

    meta = {
        "village_features": VILLAGE_FEATURE_NAMES,
        "child_features": CHILD_FEATURE_NAMES,
        "human_reason_labels": HUMAN_REASON_LABELS,
        "risk_tier_labels": {0: "GREEN", 1: "WATCH", 2: "AMBER", 3: "RED"},
    }
    (ARTIFACTS_DIR / "model_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Saved ML artifacts to", ARTIFACTS_DIR)


if __name__ == "__main__":
    train_and_save()
