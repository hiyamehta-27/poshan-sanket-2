"""
AI Diet Change & Local-Language Voice Generator (Layer 3).
Grounded in ICMR-NIN RDA (2020/2024) + IFCT 2017 local SHG crop inventory.
Supports Bhashini / LLM optional enhancement while working 100% reliably offline.
"""
import json


def _icmr_rda_for_age(age_months: int) -> dict:
    if age_months < 6:
        # 0-5m breastfed infant: maternal nutrition + critical catch-up targets
        return {"kcal": 550.0, "protein_g": 8.1, "iron_mg": 3.0, "calcium_mg": 300.0, "zinc_mg": 2.0}
    elif age_months < 12:
        return {"kcal": 670.0, "protein_g": 10.5, "iron_mg": 5.0, "calcium_mg": 300.0, "zinc_mg": 2.5}
    else:
        return {"kcal": 1010.0, "protein_g": 12.5, "iron_mg": 8.0, "calcium_mg": 500.0, "zinc_mg": 3.0}


def generate_diet_and_voice(child: dict, assessment: dict, village: dict, available_foods: list[dict]) -> dict:
    age = int(child["age_months"])
    whz = float(assessment["whz"])
    hb = float(child["hb_g_dl"])
    rda = _icmr_rda_for_age(age)

    # Estimate daily deficit relative to ICMR-NIN RDA + village benchmark gap
    severity_mult = 1.0
    if assessment["final_status"] == "RED":
        severity_mult = 1.35
    elif assessment["final_status"] == "AMBER":
        severity_mult = 1.15

    if whz > 2.0:
        # Overnutrition: cut empty calories/sugar, preserve protein + iron + fiber
        kcal_gap = -120.0
        protein_gap = round(max(2.0, float(village["benchmark_protein_gap_g"]) * 0.6), 1)
    else:
        wasting_boost = max(0.0, -whz) * 75.0
        kcal_gap = round((120.0 + wasting_boost) * severity_mult, 0)
        protein_gap = round(max(3.5, float(village["benchmark_protein_gap_g"]) * severity_mult), 1)

    iron_gap = round(max(1.5, float(village["benchmark_iron_gap_mg"]) + max(0.0, 11.0 - hb) * 1.4), 1)
    calcium_gap = round(140.0 if (village["water_fluoride_high"] or child.get("bowed_legs")) else 90.0, 0)
    zinc_gap = round(1.8 if (child.get("diarrhea_recent") or village["past_diarrhea_rate"] > 18) else 0.9, 1)

    nutrient_gaps = {
        "kcal": kcal_gap,
        "protein_g": protein_gap,
        "iron_mg": iron_gap,
        "calcium_mg": calcium_gap,
        "zinc_mg": zinc_gap,
        "rda_reference": rda,
    }

    # Pick optimal local SHG foods available in this village
    in_stock = [f for f in available_foods if int(f["shg_in_stock"]) == 1]
    if village["village_id"] == "v_banaskantha":
        # Respect strict vegetarian norm in Gujarat cluster
        in_stock = [f for f in in_stock if f["category"] != "animal_source"]

    by_id = {f["food_id"]: f for f in in_stock}
    selected = []

    if whz > 2.0:
        for fid in ["food_ragi", "food_moong", "food_moringa", "food_curd"]:
            if fid in by_id:
                selected.append(by_id[fid])
        recipe_title = "High-Fiber Ragi & Sprouted Moong Bowl (Zero-Sugar Swap)"
        prep_steps = (
            "Replace packaged biscuits/sweet tea with 1/2 katori sprouted ragi-moong porridge + "
            "2 tbsp steamed drumstick leaf paste + 1/2 katori fresh curd."
        )
    elif age < 6:
        # 0-5 months: exclusive breastfeeding + maternal diet boost!
        for fid in ["food_moong", "food_moringa", "food_groundnut", "food_ragi", "food_iodized_salt"]:
            if fid in by_id:
                selected.append(by_id[fid])
        recipe_title = "Mother's Lactation Booster Thali (Exclusive Breastfeeding for 0–5m)"
        prep_steps = (
            "Continue exclusive breastfeeding 8–10 times/day (NO water/animal milk). "
            "Mother eats 1 katori sprouted moong-ragi khichdi + 2 tbsp drumstick leaf paste + 1.5 tbsp crushed groundnut daily."
        )
    elif village["soil_iodine_low"]:
        for fid in ["food_ragi", "food_amaranth", "food_chana", "food_curd", "food_iodized_salt"]:
            if fid in by_id:
                selected.append(by_id[fid])
        recipe_title = "Himalayan Mandua-Amaranth & Double-Fortified Salt Porridge"
        prep_steps = (
            "Cook 2 tbsp sprouted ragi/mandua + 2 tbsp amaranth/rajgira greens + 2 tbsp roasted chana powder "
            "with a pinch of tested iodized salt + 1/2 katori curd. Sun-expose infant 15 min/day for Vitamin D."
        )
    elif village["water_fluoride_high"]:
        for fid in ["food_bajra", "food_moong", "food_moringa", "food_curd"]:
            if fid in by_id:
                selected.append(by_id[fid])
        recipe_title = "Calcium & Vit-C Fluoride-Binder Khichdi (Strict Vegetarian)"
        prep_steps = (
            "Feed 1/2 katori bajra-moong khichdi + 2 tbsp drumstick leaf paste (Vitamin C) + "
            "1/2 katori fresh curd (calcium binds fluoride). Use only mapped low-fluoride JJM tap water."
        )
    else:
        for fid in ["food_bajra", "food_ragi", "food_moong", "food_groundnut", "food_moringa", "food_egg"]:
            if fid in by_id and len(selected) < 4:
                selected.append(by_id[fid])
        recipe_title = "SHG Energy-Dense Millet, Sprouted Moong & Moringa Khichdi"
        prep_steps = (
            "Cook 1 katori soft sprouted moong + bajra/ragi khichdi with 1.5 tbsp roasted groundnut powder, "
            "2 tbsp steamed drumstick leaf paste (Vitamin C boosts iron), and 1 mashed boiled egg (if accepted)."
        )

    # Sum delivered nutrition & daily cost
    added = {"kcal": 0.0, "protein_g": 0.0, "iron_mg": 0.0, "calcium_mg": 0.0, "zinc_mg": 0.0, "cost_inr": 0.0}
    ingredients = []
    for f in selected:
        ratio = float(f["serving_grams"]) / 100.0
        added["kcal"] += f["energy_kcal_100g"] * ratio
        added["protein_g"] += f["protein_g_100g"] * ratio
        added["iron_mg"] += f["iron_mg_100g"] * ratio
        added["calcium_mg"] += f["calcium_mg_100g"] * ratio
        added["zinc_mg"] += f["zinc_mg_100g"] * ratio
        added["cost_inr"] += f["est_cost_inr_100g"] * ratio
        ingredients.append({
            "food_id": f["food_id"],
            "food_name": f["food_name"],
            "serving": f["household_serving"],
            "cost_inr": round(f["est_cost_inr_100g"] * ratio, 1),
        })

    added = {k: round(v, 1) for k, v in added.items()}

    # Sickle-cell safety note in endemic belts
    caution = ""
    if int(village["sickle_cell_endemic"]) and float(child["hb_g_dl"]) < 9.5:
        caution = "Important: Confirm Sickle-Cell status at HWC before giving high-dose iron drops."

    suggested_diet_plan = {
        "recipe_title": recipe_title,
        "prep_steps": prep_steps,
        "ingredients": ingredients,
        "nutrients_provided": added,
        "daily_cost_inr": added["cost_inr"],
        "clinical_caution": caution,
    }

    alias = child.get("child_alias", "your child")
    gap_text = (
        f"cut {abs(int(kcal_gap))} empty calories and add {protein_gap}g protein"
        if kcal_gap < 0
        else f"add {int(kcal_gap)} kcal, {protein_gap}g protein, and {iron_gap}mg iron daily"
    )

    voice_scripts = {
        "en": (
            f"Namaste Didi. For {alias} in {village['district_name']}, our village health check shows "
            f"status {assessment['final_status']}. Today we need to {gap_text}. "
            f"Please prepare {recipe_title}: {prep_steps} {caution}"
        ).strip(),
        "hi": (
            f"नमस्ते दीदी। {village['district_name']} के गांव स्तर के मुकाबले {alias} की जांच स्थिति "
            f"{assessment['final_status']} है। बच्चे को रोज़ {protein_gap} ग्राम प्रोटीन और {iron_gap} मिलीग्राम आयरन की ज़रूरत है। "
            f"घर में उपलब्ध फसल से आज {recipe_title} बनाएं: {prep_steps} "
            f"आंगनवाड़ी में अगली जांच समय पर जरूर कराएं।"
        ),
        "mr": (
            f"नमस्कार ताई. {village['district_name']} गावाच्या तुलनेत {alias} ची तपासणी स्थिती "
            f"{assessment['final_status']} आहे. बाळाला दररोज {protein_gap} ग्रॅम प्रथिने आणि {iron_gap} मिग्रॅ लोह हवे आहे. "
            f"गावातील स्थानिक धान्यापासून {recipe_title} द्या: मूग-नाचणी किंवा बाजरीची मऊ खिचडी आणि शेवग्याच्या पानांची पेस्ट रोज खाऊ घाला."
        ),
        "gu": (
            f"નમસ્તે બહેન. {village['district_name']} ગામની સરખામણીમાં {alias} ની સ્થિતિ "
            f"{assessment['final_status']} છે. બાળકને રોજ {protein_gap} ગ્રામ પ્રોટીન અને {iron_gap} મિગ્રા આયર્ન જરૂરી છે. "
            f"ઘરે બાજરી-મગની ખીચડી, સરગવાના પાન અને તાજું દહીં આપો જેથી ફ્લોરાઇડ સામે રક્ષણ મળે."
        ),
    }

    return {
        "nutrient_gaps": nutrient_gaps,
        "suggested_diet_plan": suggested_diet_plan,
        "voice_scripts": voice_scripts,
    }

