"""
Teammate 1 (Identity, Privacy Vault, P/X Household Map, Birth Handshake) &
Teammate 3 (Multi-Centre Mapping, Disease Allocation, Case FSM, Triple-Lock Escrow, Incentives).
"""
import hashlib
import hmac
import json
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
from backend.database import get_conn

SCHEMA_T1_T3 = Path(__file__).resolve().parent.parent / "database" / "t1_t3_schema.sql"
SECRET_SALT = b"poshan-sanket-2-dpdp-vault-key"


def tokenize_id(raw_id: str) -> str:
    digest = hmac.new(SECRET_SALT, raw_id.encode("utf-8"), hashlib.sha256).hexdigest()[:14].upper()
    return f"TOK-{digest}"


def fuzzy_name_score(a: str, b: str) -> float:
    return round(SequenceMatcher(None, a.lower().strip(), b.lower().strip()).ratio() * 100.0, 1)


def sha256_hash(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


def log_audit_view(viewer_role: str, viewer_name: str, action: str, child_token: str, purpose: str):
    conn = get_conn()
    conn.execute(
        "INSERT INTO audit_logs (viewer_role, viewer_name, action, child_token, purpose, viewed_at) VALUES (?, ?, ?, ?, ?, ?)",
        (viewer_role, viewer_name, action, child_token, purpose, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()


def init_and_seed_t1_t3():
    conn = get_conn()
    conn.executescript(SCHEMA_T1_T3.read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc).isoformat()

    if conn.execute("SELECT COUNT(*) FROM identity_vault").fetchone()[0] == 0:
        vault_rows = [
            ("PS-T2-101", "PoshanTracker", tokenize_id("ABHA-91-8821-101"), "Baby Kavya (9m)", "Sita Pawra", "2026-03-04", "F", "v_nandurbar", "XXXXXX4120", 100.0, "LINKED", 2, "QR-MH-NDB-101"),
            ("PS-T2-102", "RCH_ANMOL", tokenize_id("RCH-MH-4490-102"), "Baby Aarav (4m)", "Meena Bhil", "2026-08-02", "M", "v_nandurbar", "XXXXXX9012", 100.0, "LINKED", 1, "QR-MH-NDB-102"),
            ("PS-T2-103", "BirthReg", tokenize_id("BIRTH-2026-7712"), "Newborn Gauri (1m)", "Rekha Pawara", "2026-11-10", "F", "v_nandurbar", "XXXXXX3381", 83.5, "NEEDS_SUPERVISOR_REVIEW", 5, "QR-MH-NDB-103"),
            ("PS-T2-201", "U_WIN", tokenize_id("UWIN-MP-3301-201"), "Baby Rohan (16m)", "Kanta Sahariya", "2025-08-05", "M", "v_sheopur", "XXXXXX1198", 100.0, "LINKED", 4, "QR-MP-SHP-201"),
            ("PS-T2-202", "NoRecord_VHND", tokenize_id("TEMP-VHND-202"), "Baby Laxmi (11m, Migrant)", "Sunita Adivasi", "2026-01-12", "F", "v_sheopur", "XXXXXX0000", 62.0, "ENROLLED_NO_RECORD", 0, "QR-MP-SHP-202"),
            ("PS-T2-301", "PoshanTracker", tokenize_id("ABHA-91-5520-301"), "Baby Meera (18m)", "Kamla Negi", "2025-06-14", "F", "v_chamoli", "XXXXXX7741", 100.0, "LINKED", 2, "QR-UK-CHM-301"),
            ("PS-T2-401", "PoshanTracker", tokenize_id("ABHA-91-7102-401"), "Baby Dev (14m)", "Hetal Chaudhary", "2025-10-08", "M", "v_banaskantha", "XXXXXX6650", 100.0, "LINKED", 3, "QR-GJ-BNS-401"),
            ("PS-T2-501", "RCH_ANMOL", tokenize_id("RCH-KL-9914-501"), "Baby Nivaan (20m)", "Anjali Nair", "2025-04-01", "M", "v_kottayam", "XXXXXX8833", 100.0, "LINKED", 1, "QR-KL-KTM-501"),
        ]
        for row in vault_rows:
            conn.execute(
                """INSERT INTO identity_vault (
                    child_token, source_system, hashed_health_id, display_alias, mother_name, dob, sex,
                    village_id, mobile_masked, match_confidence, reconcile_status, birth_handshake_days,
                    qr_passport_code, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (*row, now),
            )

    if conn.execute("SELECT COUNT(*) FROM household_marks").fetchone()[0] == 0:
        houses = [
            ("H-NDB-01", "v_nandurbar", "Khadki Pada", "Pawra Household #1", 2, 0, "P", 0),
            ("H-NDB-02", "v_nandurbar", "Khadki Pada", "Bhil Household #2", 1, 1, "P", 0),
            ("H-NDB-03", "v_nandurbar", "Toranmal Ridge", "Migrant Sugarcane Family #3", 1, 0, "X-M", 1),
            ("H-NDB-04", "v_nandurbar", "Toranmal Ridge", "Forest Hamlet #4", 2, 1, "X-L", 1),
            ("H-NDB-05", "v_nandurbar", "Lower Pada", "Elder-Led Household #5", 1, 0, "X-H", 1),
            ("H-SHP-01", "v_sheopur", "Goras Sahariya", "Sahariya House #1", 2, 1, "P", 0),
            ("H-SHP-02", "v_sheopur", "Karahal East", "Brick-Kiln Migrant #2", 1, 0, "X-M", 1),
            ("H-CHM-01", "v_chamoli", "Upper Joshimath", "Negi Household #1", 1, 0, "P", 0),
            ("H-BNS-01", "v_banaskantha", "Tharad West", "Chaudhary House #1", 1, 1, "P", 0),
            ("H-KTM-01", "v_kottayam", "Ettumanoor Ward 4", "Nair Household #1", 1, 0, "P", 0),
        ]
        for h in houses:
            conn.execute(
                "INSERT INTO household_marks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (*h, now),
            )

    if conn.execute("SELECT COUNT(*) FROM centres_and_facilities").fetchone()[0] == 0:
        centres = [
            # Nandurbar complete care ecosystem
            ("CTR-NDB-NITI", "v_nandurbar", "Dhadgaon NITI Aayog Block Hub", "NITI_HUB", 21.825, 74.221, json.dumps(["KPI Tracking", "Stockout Escalation", "Equipment Audit"]), 0, 0, 1, "OK", 1, "Tracks manager & supply delays separately from AWWs"),
            ("CTR-NDB-AWC", "v_nandurbar", "Toranmal AWC #14 + Poshan Vatika", "AWC", 21.878, 74.462, json.dumps(["Growth Monitoring", "Uncomplicated MAM", "Moringa Harvest"]), 0, 0, 1, "OK", 1, "90s BLE checkup & community nutri-garden"),
            ("CTR-NDB-SHG", "v_nandurbar", "Ann-Swaraj Women SHG Kitchen", "SHG_KITCHEN", 21.869, 74.455, json.dumps(["Uncomplicated Wasting Meals", "Ragi-Moong THR", "Local Millets"]), 0, 0, 1, "OK", 1, "Supplies fresh hot meals & fortified THR"),
            ("CTR-NDB-HWC", "v_nandurbar", "Khadki Health & Wellness Centre", "HWC", 21.855, 74.410, json.dumps(["Sickle-Cell Lab", "Anemia Screening", "ANC", "ORS-Zinc"]), 2, 4, 1, "OK", 1, "Has point-of-care Sickle-Cell & TrueHb testing"),
            ("CTR-NDB-NRC1", "v_nandurbar", "Dhadgaon Primary NRC", "NRC", 21.820, 74.215, json.dumps(["Severe Wasting SAM", "Infant <6m Stabilization", "F-75 / F-100"]), 2, 10, 1, "OK", 1, "Primary inpatient SAM stabilization centre"),
            ("CTR-NDB-NRC2", "v_nandurbar", "Nandurbar District Overflow NRC", "NRC", 21.370, 74.240, json.dumps(["Severe Wasting SAM", "Pediatric ICU", "Overflow Bed"]), 8, 20, 1, "OK", 1, "Backup NRC when Dhadgaon is full or road cut off"),
            ("CTR-NDB-MMU", "v_nandurbar", "Satpura Mobile Medical Unit (MMU)", "MMU", 21.890, 74.490, json.dumps(["Monsoon Cutoff Rescue", "RUTF Drop", "MO Visit"]), 0, 0, 1, "OK", 1, "Reaches cut-off hamlets during monsoon"),

            # Sheopur
            ("CTR-SHP-AWC", "v_sheopur", "Goras AWC #07 + Poshan Vatika", "AWC", 25.493, 77.056, json.dumps(["Uncomplicated MAM", "WASH Zinc+ORS"]), 0, 0, 1, "OK", 1, "Sahariya hamlet AWC"),
            ("CTR-SHP-SHG", "v_sheopur", "Karahal SHG Millet Kitchen", "SHG_KITCHEN", 25.485, 77.048, json.dumps(["Bajra-Chana THR", "Uncomplicated Wasting Meals"]), 0, 0, 1, "OK", 1, "Local smallholder procurement"),
            ("CTR-SHP-PHC", "v_sheopur", "Karahal PHC & Nutrition Lab", "PHC", 25.480, 77.065, json.dumps(["Vitamin-A Protocol", "Severe Anemia", "Diarrhea Stabilization"]), 4, 6, 1, "OK", 1, "Block PHC with lab & MO"),
            ("CTR-SHP-NRC", "v_sheopur", "Sheopur District NRC", "NRC", 25.668, 76.698, json.dumps(["Severe Wasting SAM", "Infant <6m Stabilization"]), 5, 16, 1, "OK", 1, "District NRC"),

            # Chamoli
            ("CTR-CHM-HWC", "v_chamoli", "Joshimath HWC & Salt-Iodine Lab", "HWC", 30.556, 79.566, json.dumps(["Goitre / Thyroid Check", "Salt Iodine Test", "Vitamin D"]), 2, 4, 1, "OK", 1, "High-altitude iodine & winter KMC clinic"),
            ("CTR-CHM-NRC", "v_chamoli", "Chamoli Gopeshwar NRC", "NRC", 30.412, 79.322, json.dumps(["Severe Wasting SAM", "Hypothermia LBW"]), 4, 10, 1, "OK", 1, "Mountain NRC"),

            # Banaskantha
            ("CTR-BNS-HWC", "v_banaskantha", "Tharad HWC & JJM Water Lab", "HWC", 24.396, 71.627, json.dumps(["Fluorosis Check", "Vitamin D / Calcium", "Anemia"]), 2, 4, 1, "OK", 1, "Fluoride-safe water routing & calcium support"),
            ("CTR-BNS-SHG", "v_banaskantha", "Dhanera Pure-Veg SHG Kitchen", "SHG_KITCHEN", 24.510, 72.020, json.dumps(["Uncomplicated MAM", "Bajra-Moong-Curd Meals"]), 0, 0, 1, "OK", 1, "100% vegetarian fortified meals"),

            # Kottayam
            ("CTR-KTM-HWC", "v_kottayam", "Ettumanoor HWC Lifestyle & GDM Clinic", "HWC", 9.670, 76.561, json.dumps(["Overweight Counselling", "GDM Sugar Screening", "Anemia"]), 3, 6, 1, "OK", 1, "Childhood obesity & maternal diabetes screening"),
            ("CTR-KTM-PHC", "v_kottayam", "Kottayam CHC Pediatric Unit", "PHC", 9.591, 76.522, json.dumps(["Severe Wasting SAM", "Pediatric Care"]), 6, 12, 1, "OK", 1, "Referral CHC"),
        ]
        for c in centres:
            conn.execute("INSERT INTO centres_and_facilities VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", c)

    if conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0] == 0:
        seed_cases = [
            ("CASE-001", "PS-T2-102", "Baby Aarav (4m, Nandurbar — Urgent)", "v_nandurbar", "RED", "Severe Wasting (<6m Infant) + Low Appetite", "CTR-NDB-NRC1", "Dhadgaon Primary NRC", "Matched to NRC: <6m infant with severe wasting requires inpatient stabilization bed & paediatrician.", "clinically_assessed", "L2_SUPERVISOR_ANM", 18, 48, "Appetite test failed; admitted to NRC bed #4.", None, 0),
            ("CASE-002", "PS-T2-101", "Baby Kavya (9m, Nandurbar)", "v_nandurbar", "AMBER", "Moderate Wasting + Possible Sickle-Cell Anemia", "CTR-NDB-HWC", "Khadki Health & Wellness Centre", "Allocated to HWC Lab + SHG Kitchen (NOT hospital): needs Sickle-Cell screening before iron + local fortified meals.", "visited", "L1_AWW", 36, 168, None, None, 0),
            ("CASE-003", "PS-T2-201", "Baby Rohan (16m, Sheopur Sahariya)", "v_sheopur", "AMBER", "Moderate Wasting + Vitamin-A Bitot Spots", "CTR-SHP-PHC", "Karahal PHC & Nutrition Lab", "Allocated to PHC Lab + SHG Millet Kitchen for Vitamin-A protocol & energy-dense Bajra-Chana meals.", "opened", "L1_AWW", 54, 168, None, None, 0),
            ("CASE-004", "PS-T2-301", "Baby Meera (18m, Chamoli Himalayan)", "v_chamoli", "AMBER", "Suspected Goitre / Iodine & Vit-D Deficiency", "CTR-CHM-HWC", "Joshimath HWC & Salt-Iodine Lab", "Allocated to HWC Thyroid/Salt Lab (NOT general hospital): targeted goitre & salt-iodization check.", "visited", "L1_AWW", 24, 168, None, None, 0),
            ("CASE-005", "PS-T2-501", "Baby Nivaan (20m, Kottayam Peri-Urban)", "v_kottayam", "WATCH", "Childhood Overweight (WHZ > +2 SD) + Anemia", "CTR-KTM-HWC", "Ettumanoor HWC Lifestyle & GDM Clinic", "Allocated to HWC Lifestyle Clinic for sugar/junk-food swap & hemoglobin follow-up.", "opened", "L1_AWW", 12, 168, None, None, 0),
        ]
        for sc in seed_cases:
            conn.execute("INSERT INTO cases VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (*sc, now, now))

    if conn.execute("SELECT COUNT(*) FROM escrow_ledger").fetchone()[0] == 0:
        prev = "0" * 24
        h1 = sha256_hash(f"{prev}|v_nandurbar|BATCH-SHG-01|100.0|100.0|RELEASED")
        conn.execute(
            """INSERT INTO escrow_ledger (
                village_id, shg_batch_qr, supplied_kg, matru_samiti_kg, beneficiary_count, expected_kg,
                mismatch_pct, lock1_supply, lock2_matru, lock3_audit, escrow_status, payout_inr,
                prev_hash, entry_hash, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("v_nandurbar", "BATCH-SHG-01", 100.0, 100.0, 40, 100.0, 0.0, 1, 1, 1, "RELEASED_ERUPI", 6500.0, prev, h1, now),
        )

    if conn.execute("SELECT COUNT(*) FROM worker_incentives").fetchone()[0] == 0:
        bonuses = [
            ("v_nandurbar", "Sunita Tai (AWW #14)", "BIRTH_HANDSHAKE", 50.0, "PS-T2-102 onboarded in 1 day (<7d)", "APPROVED_DBT"),
            ("v_nandurbar", "Sunita Tai (AWW #14)", "DATA_QUALITY", 500.0, "Monthly Data Quality Score: 94% (>90%)", "APPROVED_DBT"),
            ("v_sheopur", "Rekha Didi (AWW #07)", "SLA_FOLLOWUP", 100.0, "Red/Amber home follow-up completed within 48h", "APPROVED_DBT"),
            ("v_chamoli", "Geeta Devi (AWW #03)", "SAM_RECOVERY", 250.0, "Verified SAM -> MAM -> Normal graduation", "APPROVED_DBT"),
        ]
        for b in bonuses:
            conn.execute(
                "INSERT INTO worker_incentives (village_id, aww_name, milestone_type, amount_inr, evidence_ref, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (*b, now),
            )

    if conn.execute("SELECT COUNT(*) FROM audit_logs").fetchone()[0] == 0:
        conn.execute(
            "INSERT INTO audit_logs (viewer_role, viewer_name, action, child_token, purpose, viewed_at) VALUES (?, ?, ?, ?, ?, ?)",
            ("AWW", "Sunita Tai", "VIEW_WORKLIST", "PS-T2-101", "Daily village follow-up check", now),
        )

    conn.commit()
    conn.close()


def allocate_best_centre(village_id: str, severity: str, suspected_conditions: list[str], age_months: int) -> dict:
    """
    Disease-to-Facility Smart Allocator:
    Matches child's specific condition to the right institute (AWC, SHG Kitchen, HWC, PHC, NRC, MMU)
    instead of sending everyone blindly to a hospital, with automatic overflow if NRC full or road blocked.
    """
    conn = get_conn()
    centres = [dict(r) for r in conn.execute("SELECT * FROM centres_and_facilities").fetchall()]
    conn.close()

    local = [c for c in centres if c["village_id"] == village_id]
    joined_cond = " ".join(suspected_conditions).lower()

    def pick_by_type(types: list[str], require_bed: bool = False):
        for t in types:
            for c in local:
                if c["centre_type"] == t and c["road_passable"] == 1 and c["mo_on_duty"] == 1:
                    if not require_bed or c["available_beds"] > 0:
                        return c
        # Overflow across district if local NRC full or road blocked
        for t in types:
            for c in centres:
                if c["centre_type"] == t and c["road_passable"] == 1 and c["mo_on_duty"] == 1:
                    if not require_bed or c["available_beds"] > 0:
                        return c
        return local[0] if local else centres[0]

    if severity == "RED" or (age_months < 6 and severity == "AMBER" and "sam" in joined_cond):
        chosen = pick_by_type(["NRC", "PHC"], require_bed=True)
        local_nrc = next((c for c in local if c["centre_type"] == "NRC"), None)
        if local_nrc and chosen["centre_id"] != local_nrc["centre_id"]:
            reason = f"OVERFLOW ROUTED: Local {local_nrc['centre_name']} unavailable (full/road cut off) -> auto-allocated bed at {chosen['centre_name']} + Block MO alerted."
        else:
            reason = f"Critical / <6m SAM routed to {chosen['centre_name']} (live beds available: {chosen['available_beds']})."
    elif "sickle" in joined_cond or "goitre" in joined_cond or "iodine" in joined_cond or "fluorosis" in joined_cond or "overweight" in joined_cond:
        chosen = pick_by_type(["HWC", "PHC"])
        reason = f"Targeted Condition Match: Routed to {chosen['centre_name']} (has specific lab/counselling kit; hospital bed saved)."
    elif "vitamin-a" in joined_cond:
        chosen = pick_by_type(["PHC", "HWC"])
        reason = f"Micronutrient Protocol Match: Routed to {chosen['centre_name']} for Vitamin-A & nutrition follow-up."
    else:
        chosen = pick_by_type(["SHG_KITCHEN", "AWC", "HWC"])
        reason = f"Community Care Match: Managed at {chosen['centre_name']} with local fortified meals & 7-day AWW check (no hospital needed)."

    return {
        "centre_id": chosen["centre_id"],
        "centre_name": chosen["centre_name"],
        "centre_type": chosen["centre_type"],
        "allocation_reason": reason,
    }

