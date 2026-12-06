"""
Fixed Medical Rules Engine (Always Runs First — Zero ML Delay for Emergencies).
Uses exact WHO 2006 LMS Growth Standards JSON tables + CMAM 2023/WHO 2023-2026 rules
separated strictly for 0-5 months vs 6-23+ months.
"""
import json
import math
from pathlib import Path
from typing import Dict, Tuple

LMS_DIR = Path(__file__).resolve().parent.parent / "ml" / "data" / "who_lms"


def _load_lms_table(filename: str, key_col: str) -> list[Tuple[float, float, float, float]]:
    rows = json.loads((LMS_DIR / filename).read_text(encoding="utf-8"))
    parsed = []
    for r in rows:
        parsed.append((float(r[key_col]), float(r["L"]), float(r["M"]), float(r["S"])))
    parsed.sort(key=lambda x: x[0])
    return parsed


class WHOStandards:
    def __init__(self):
        self.wfa = {
            "M": _load_lms_table("wfa_boys_0_5_zscores.json", "Month"),
            "F": _load_lms_table("wfa_girls_0_5_zscores.json", "Month"),
        }
        self.lhfa = {
            "M": _load_lms_table("lhfa_boys_0_5_zscores.json", "Month"),
            "F": _load_lms_table("lhfa_girls_0_5_zscores.json", "Month"),
        }
        self.wfl = {
            "M": _load_lms_table("wfl_boys_0_2_zscores.json", "Length"),
            "F": _load_lms_table("wfl_girls_0_2_zscores.json", "Length"),
        }
        self.wfh = {
            "M": _load_lms_table("wfh_boys_2_5_zscores.json", "Height"),
            "F": _load_lms_table("wfh_girls_2_5_zscores.json", "Height"),
        }

    @staticmethod
    def _interpolate_lms(table: list[Tuple[float, float, float, float]], x: float) -> Tuple[float, float, float]:
        if x <= table[0][0]:
            return table[0][1], table[0][2], table[0][3]
        if x >= table[-1][0]:
            return table[-1][1], table[-1][2], table[-1][3]
        for i in range(len(table) - 1):
            x0, l0, m0, s0 = table[i]
            x1, l1, m1, s1 = table[i + 1]
            if x0 <= x <= x1:
                t = (x - x0) / (x1 - x0) if x1 != x0 else 0.0
                return (
                    l0 + t * (l1 - l0),
                    m0 + t * (m1 - m0),
                    s0 + t * (s1 - s0),
                )
        return table[-1][1], table[-1][2], table[-1][3]

    @staticmethod
    def _lms_zscore(val: float, L: float, M: float, S: float) -> float:
        if val <= 0 or M <= 0 or S <= 0:
            return 0.0
        if abs(L) < 1e-6:
            z = math.log(val / M) / S
        else:
            z = ((val / M) ** L - 1.0) / (L * S)

        # WHO 2006 restricted tail adjustment for |z| > 3
        if z > 3.0:
            sd3pos = M * ((1.0 + L * S * 3.0) ** (1.0 / L)) if abs(L) >= 1e-6 else M * math.exp(3.0 * S)
            sd2pos = M * ((1.0 + L * S * 2.0) ** (1.0 / L)) if abs(L) >= 1e-6 else M * math.exp(2.0 * S)
            sd23pos = sd3pos - sd2pos
            if sd23pos > 0:
                z = 3.0 + (val - sd3pos) / sd23pos
        elif z < -3.0:
            sd3neg = M * ((1.0 + L * S * (-3.0)) ** (1.0 / L)) if abs(L) >= 1e-6 else M * math.exp(-3.0 * S)
            sd2neg = M * ((1.0 + L * S * (-2.0)) ** (1.0 / L)) if abs(L) >= 1e-6 else M * math.exp(-2.0 * S)
            sd23neg = sd2neg - sd3neg
            if sd23neg > 0:
                z = -3.0 + (val - sd3neg) / sd23neg
        return round(z, 2)

    def compute_zscores(self, sex: str, age_months: float, weight_kg: float, length_cm: float) -> Dict[str, float]:
        s = "M" if str(sex).upper().startswith("M") else "F"
        l_wfa, m_wfa, s_wfa = self._interpolate_lms(self.wfa[s], age_months)
        l_hfa, m_hfa, s_hfa = self._interpolate_lms(self.lhfa[s], age_months)

        wfl_table = self.wfl[s] if age_months < 24 else self.wfh[s]
        l_wfl, m_wfl, s_wfl = self._interpolate_lms(wfl_table, length_cm)

        return {
            "waz": self._lms_zscore(weight_kg, l_wfa, m_wfa, s_wfa),
            "haz": self._lms_zscore(length_cm, l_hfa, m_hfa, s_hfa),
            "whz": self._lms_zscore(weight_kg, l_wfl, m_wfl, s_wfl),
            "who_median_weight_kg": round(m_wfa, 2),
            "who_median_length_cm": round(m_hfa, 1),
        }


WHO_CALC = WHOStandards()


def evaluate_clinical_guardrails(child: dict) -> dict:
    """
    Runs deterministic WHO + CMAM clinical safety rules BEFORE ML.
    """
    z = WHO_CALC.compute_zscores(
        sex=child["sex"],
        age_months=float(child["age_months"]),
        weight_kg=float(child["weight_kg"]),
        length_cm=float(child["length_cm"]),
    )
    whz, haz, waz = z["whz"], z["haz"], z["waz"]
    age = int(child["age_months"])
    muac = child.get("muac_cm")
    hb = float(child["hb_g_dl"])
    oedema = int(child.get("oedema", 0))
    danger = int(child.get("danger_signs", 0))
    bw = float(child.get("birth_weight_kg", 2.7))
    vel = float(child.get("growth_velocity_g_mo", 200.0))

    # WHO Implausibility check (prompts re-measure, never blocks emergency referral)
    implausible_msgs = []
    if whz < -5.0 or whz > 5.0:
        implausible_msgs.append(f"WHZ={whz} outside WHO plausible range (-5 to +5); re-measure infant length & weight.")
    if haz < -6.0 or haz > 6.0:
        implausible_msgs.append(f"HAZ={haz} outside WHO plausible range (-6 to +6); check infantometer knee alignment.")
    if waz < -6.0 or waz > 5.0:
        implausible_msgs.append(f"WAZ={waz} outside WHO plausible range (-6 to +5); re-weigh on tared scale.")

    who_plausible = 0 if implausible_msgs else 1
    plausibility_note = " | ".join(implausible_msgs) if implausible_msgs else "Measurements within WHO plausibility limits."

    # Age-specific CMAM & WHO 2023/2026 Rules
    triggers = []
    status = "GREEN"

    if danger:
        status = "RED"
        triggers.append("Danger signs present: immediate same-day Medical Officer / NRC emergency check.")
    if oedema:
        status = "RED"
        triggers.append("Bilateral pitting oedema: immediate same-day clinical referral.")

    if age <= 5:
        # 0-5 months strict separate protocol
        if whz < -3.0 or waz < -3.0:
            status = "RED"
            triggers.append(f"Infant 0-5m severe deficit (WHZ={whz}, WAZ={waz} < -3 SD): same-day MO review & NRC per CMAM.")
        elif (
            whz < -2.0
            or waz < -2.0
            or (age >= 1.5 and muac is not None and muac < 11.0)
            or bw < 2.5
            or vel <= 20.0
        ):
            if status != "RED":
                status = "AMBER"
            triggers.append("Infant 0-5m risk (WHZ/WAZ < -2, MUAC < 11.0 cm, LBW < 2.5kg, or flat growth): AWW-ASHA visit <72h, MO <7d.")
    else:
        # 6-23+ months protocol
        if whz < -3.0 or waz < -3.0 or (muac is not None and muac < 11.5) or hb < 7.0:
            status = "RED"
            triggers.append(f"Severe wasting/underweight or severe anemia (WHZ={whz}, MUAC={muac}, Hb={hb}): appetite test + MO review 3-5d / NRC.")
        elif (-3.0 <= whz < -2.0) or (muac is not None and 11.5 <= muac < 12.5) or vel <= 50.0 or hb < 9.5:
            if status != "RED":
                status = "AMBER"
            triggers.append("Moderate wasting/anemia or static weight over 2 weighings: 7-day home visit + fortified SHG ration.")

    # Overnutrition / Watch triggers
    if whz > 2.0:
        if status == "GREEN":
            status = "WATCH"
        triggers.append(f"Overweight flag (WHZ={whz} > +2 SD): swap sugary/packaged snacks for high-fiber millets.")
    elif int(child.get("mother_under_19", 0)) == 1 or hb < 11.0:
        if status == "GREEN":
            status = "WATCH"
        triggers.append("Watch tier: mild anemia or adolescent mother (<19 yrs) — prioritize next contact.")

    if not triggers:
        triggers.append("All WHO anthropometric & danger-sign checks normal.")

    return {
        **z,
        "who_plausible": who_plausible,
        "plausibility_note": plausibility_note,
        "rule_status": status,
        "rule_trigger": " ".join(triggers),
    }

