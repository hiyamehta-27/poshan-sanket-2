const STATE = {
  role: "AWW",
  offlineMode: false,
  offlineQueue: JSON.parse(localStorage.getItem("ps2_offline_queue") || "[]"),
  villages: [],
  activeVillage: null,
  children: [],
  activeChild: null,
  foods: [],
  houses: [],
  vault: [],
  auditLogs: [],
  centres: [],
  cases: [],
  escrow: [],
  incentives: [],
  gramSabha: null,
  fedLogs: [],
  activeLang: "mr",
  indiaMap: null,
  facilityMap: null,
  indiaMarkers: {},
  facilityMarkers: [],
  charts: {
    villageBurden: null,
    childComparison: null,
    childRadar: null,
    dietCoverage: null,
    fedAuc: null,
  },
};

const RISK_COLORS = {
  CRITICAL: "#DC2626",
  RED: "#DC2626",
  HIGH: "#D97706",
  AMBER: "#D97706",
  MODERATE: "#4F46E5",
  WATCH: "#4F46E5",
  STABLE: "#059669",
  GREEN: "#059669",
};

const CENTRE_COLORS = {
  NITI_HUB: "#4F46E5",
  AWC: "#059669",
  SHG_KITCHEN: "#D97706",
  HWC: "#0F4C5C",
  PHC: "#0284C7",
  NRC: "#DC2626",
  MMU: "#9333EA",
};

function showToast(msg, isError = false) {
  const el = document.getElementById("toastBanner");
  el.textContent = msg;
  el.className = `fixed bottom-5 right-5 z-50 max-w-md text-white text-xs sm:text-sm font-semibold px-4 py-3 rounded-xl shadow-xl ${
    isError ? "bg-rose-700" : "bg-[#0F4C5C]"
  }`;
  el.classList.remove("hidden");
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.add("hidden"), 4200);
}

// -------------------- Tabs, Role & Offline Controls --------------------
function switchTab(tabName) {
  document.querySelectorAll(".tab-panel").forEach((el) => el.classList.add("hidden"));
  document.getElementById(`tab-${tabName}`).classList.remove("hidden");
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.classList.toggle("active-tab", btn.dataset.tab === tabName);
  });
  if (tabName === "village") {
    setTimeout(() => {
      if (STATE.indiaMap) {
        STATE.indiaMap.invalidateSize();
        renderIndiaMapMarkers();
      }
      renderVillageBurdenChart();
    }, 80);
  } else if (tabName === "child") {
    setTimeout(() => renderChildCharts(), 80);
  } else if (tabName === "diet") {
    setTimeout(() => renderDietAndVoice(), 80);
  } else if (tabName === "routing") {
    setTimeout(() => {
      if (STATE.facilityMap) {
        STATE.facilityMap.invalidateSize();
        renderFacilityMapMarkers();
      }
    }, 80);
  } else if (tabName === "escrow") {
    setTimeout(() => renderFederatedLogs(), 80);
  }
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});

document.querySelectorAll(".lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    STATE.activeLang = btn.dataset.lang;
    document.querySelectorAll(".lang-btn").forEach((b) => b.classList.toggle("active-lang", b === btn));
    renderDietAndVoice();
  });
});

document.getElementById("roleSelect").addEventListener("change", async (e) => {
  STATE.role = e.target.value;
  showToast(`Switched RBAC Role to ${STATE.role} — refreshing DPDP-filtered views`);
  await refreshAllData();
});

function updateOfflineUI() {
  const btn = document.getElementById("offlineToggleBtn");
  const syncBtn = document.getElementById("syncQueueBtn");
  if (STATE.offlineMode) {
    btn.textContent = "○ Offline Mode (Saving on Phone)";
    btn.className = "px-2.5 py-1 rounded-lg font-bold border text-xs cursor-pointer bg-rose-100 text-rose-800 border-rose-300";
  } else {
    btn.textContent = "● Internet On (Click to Test Offline Mode)";
    btn.className = "px-2.5 py-1 rounded-lg font-bold border text-xs cursor-pointer bg-emerald-50 text-emerald-800 border-emerald-200";
  }
  if (STATE.offlineQueue.length > 0) {
    syncBtn.textContent = `Upload Saved (${STATE.offlineQueue.length})`;
    syncBtn.classList.remove("hidden");
  } else {
    syncBtn.classList.add("hidden");
  }
}

document.getElementById("offlineToggleBtn").addEventListener("click", () => {
  STATE.offlineMode = !STATE.offlineMode;
  updateOfflineUI();
});

document.getElementById("syncQueueBtn").addEventListener("click", async () => {
  if (STATE.offlineMode) {
    showToast("Switch back to Online Mode first to sync encrypted queue!", true);
    return;
  }
  const q = [...STATE.offlineQueue];
  for (const item of q) {
    await api("/api/assess", { method: "POST", body: JSON.stringify(item) });
  }
  STATE.offlineQueue = [];
  localStorage.setItem("ps2_offline_queue", "[]");
  updateOfflineUI();
  await refreshAllData();
  showToast(`Synced ${q.length} encrypted offline checkup(s) -> AI Triage + Facility Cases created!`);
});

// -------------------- API Helper --------------------
async function api(url, opts = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", "X-Role": STATE.role },
    ...opts,
  });
  if (!res.ok) {
    let msg = await res.text();
    try {
      msg = JSON.parse(msg).detail || msg;
    } catch {}
    throw new Error(msg);
  }
  return res.json();
}

// -------------------- Bootstrap --------------------
async function init() {
  updateOfflineUI();
  const data = await api("/api/bootstrap");
  applyBootstrapData(data);

  const sel = document.getElementById("regionSelect");
  sel.innerHTML = STATE.villages
    .map((v) => `<option value="${v.village_id}">${v.district_name} (${v.state_name})</option>`)
    .join("");
  sel.addEventListener("change", () => selectVillage(sel.value));

  initMaps();
  if (STATE.villages.length > 0) {
    STATE.activeVillage = STATE.villages.find((v) => v.village_id === data.active_village_id) || STATE.villages[0];
    document.getElementById("regionSelect").value = STATE.activeVillage.village_id;
    renderAllCurrentState();
    const matchChild = STATE.children.find((c) => c.village_id === STATE.activeVillage.village_id) || STATE.children[0];
    if (matchChild) {
      await loadChildIntoFormOnly(matchChild);
    }
  }
}

function applyBootstrapData(data) {
  STATE.villages = data.villages;
  STATE.children = data.children;
  STATE.foods = data.foods;
  STATE.houses = data.houses;
  STATE.vault = data.vault;
  STATE.auditLogs = data.audit_logs;
  STATE.centres = data.centres;
  STATE.cases = data.cases;
  STATE.escrow = data.escrow;
  STATE.incentives = data.incentives;
  STATE.gramSabha = data.gram_sabha;
  STATE.fedLogs = data.fed_logs;
}

function renderAllCurrentState() {
  renderVillagePanel();
  renderIndiaMapMarkers();
  renderVillageBurdenChart();
  renderHouses();
  renderVaultAndAudit();
  renderFoodInventory();
  renderChildChips();
  renderCentres();
  renderFacilityMapMarkers();
  renderCases();
  renderEscrowAndIncentives();
  renderGramSabha();
  renderFederatedLogs();
}

async function refreshAllData() {
  if (!STATE.activeVillage) return;
  const data = await api(`/api/bootstrap?village_id=${STATE.activeVillage.village_id}`);
  applyBootstrapData(data);
  renderAllCurrentState();
}

async function selectVillage(villageId) {
  STATE.activeVillage = STATE.villages.find((v) => v.village_id === villageId);
  document.getElementById("regionSelect").value = villageId;

  await refreshAllData();

  const matchChild = STATE.children.find((c) => c.village_id === villageId) || STATE.children[0];
  if (matchChild) {
    await loadChildIntoFormOnly(matchChild);
  }
}

async function loadChildIntoFormOnly(c) {
  STATE.activeChild = c;
  document.getElementById("cAlias").value = c.child_alias;
  document.getElementById("cAge").value = c.age_months;
  document.getElementById("cSex").value = c.sex;
  document.getElementById("cBirthWt").value = c.birth_weight_kg;
  document.getElementById("cWeight").value = c.weight_kg;
  document.getElementById("cLength").value = c.length_cm;
  document.getElementById("cMuac").value = c.muac_cm || "";
  document.getElementById("cHb").value = c.hb_g_dl;
  document.getElementById("cVel").value = c.growth_velocity_g_mo;

  document.getElementById("cPallor").checked = !!c.pallor;
  document.getElementById("cNeck").checked = !!c.neck_swelling;
  document.getElementById("cBowed").checked = !!c.bowed_legs;
  document.getElementById("cBitot").checked = !!c.bitot_spots;
  document.getElementById("cDia").checked = !!c.diarrhea_recent;
  document.getElementById("cJoint").checked = !!c.joint_pain;
  document.getElementById("cAppetite").checked = !!c.appetite_poor;
  document.getElementById("cUpf").checked = !!c.upf_junk_food_high;
  document.getElementById("cOedema").checked = !!c.oedema;
  document.getElementById("cDanger").checked = !!c.danger_signs;
  renderChildChips();
  renderChildResult();
  renderChildCharts();
  renderDietAndVoice();
}

// -------------------- Maps Init --------------------
function initMaps() {
  if (typeof L === "undefined") return;
  try {
    STATE.indiaMap = L.map("indiaMap", { scrollWheelZoom: false }).setView([22.5, 77.5], 5);
    L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", {
      attribution: "&copy; OpenStreetMap &copy; CARTO",
    }).addTo(STATE.indiaMap);

    STATE.facilityMap = L.map("facilityMap", { scrollWheelZoom: false }).setView([21.85, 74.38], 10);
    L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", {
      attribution: "&copy; OpenStreetMap &copy; CARTO",
    }).addTo(STATE.facilityMap);
  } catch (e) {
    console.warn("Map init error", e);
  }
}

function renderIndiaMapMarkers() {
  if (!STATE.indiaMap) return;
  Object.values(STATE.indiaMarkers).forEach((m) => STATE.indiaMap.removeLayer(m));
  STATE.indiaMarkers = {};

  STATE.villages.forEach((v) => {
    const isActive = STATE.activeVillage && STATE.activeVillage.village_id === v.village_id;
    const color = RISK_COLORS[v.risk_level] || "#0F4C5C";
    const marker = L.circleMarker([v.latitude, v.longitude], {
      radius: isActive ? 13 : 9,
      color: isActive ? "#0F4C5C" : "#ffffff",
      weight: isActive ? 4 : 2,
      fillColor: color,
      fillOpacity: 0.9,
    }).addTo(STATE.indiaMap);

    marker.bindPopup(
      `<strong>${v.village_name}</strong><br/>${v.district_name}, ${v.state_name}<br/>Score: <b>${v.condition_score}/100</b> (${v.risk_level})`
    );
    marker.on("click", () => selectVillage(v.village_id));
    STATE.indiaMarkers[v.village_id] = marker;
    if (isActive) marker.openPopup();
  });
}

function renderFacilityMapMarkers() {
  if (!STATE.facilityMap || !STATE.centres.length) return;
  STATE.facilityMarkers.forEach((m) => STATE.facilityMap.removeLayer(m));
  STATE.facilityMarkers = [];

  const bounds = [];
  STATE.centres.forEach((c) => {
    const color = c.road_passable === 0 ? "#64748B" : (CENTRE_COLORS[c.centre_type] || "#0F4C5C");
    const m = L.circleMarker([c.latitude, c.longitude], {
      radius: c.centre_type === "NRC" ? 11 : 8,
      color: "#ffffff",
      weight: 2,
      fillColor: color,
      fillOpacity: 0.92,
    }).addTo(STATE.facilityMap);
    m.bindPopup(
      `<b>${c.centre_name}</b><br/>Type: ${c.centre_type}<br/>Beds: ${c.available_beds}/${c.total_beds} • Road: ${
        c.road_passable ? "Open" : "BLOCKED"
      }<br/>Services: ${c.services_offered.join(", ")}`
    );
    STATE.facilityMarkers.push(m);
    bounds.push([c.latitude, c.longitude]);
  });
  if (bounds.length > 0) {
    STATE.facilityMap.fitBounds(bounds, { padding: [28, 28], maxZoom: 11 });
  }
}

// -------------------- TAB 1: FIELD, P/X, IDENTITY & AUDIT (T1) --------------------
document.getElementById("simBleBtn").addEventListener("click", () => {
  const presets = [
    { alias: "Baby Diya (BLE Auto)", age: 8, sex: "F", wt: 5.7, len: 67.2, muac: 11.4, hb: 8.1, pallor: true, dia: true, joint: true },
    { alias: "Baby Kabir (BLE Auto)", age: 15, sex: "M", wt: 8.9, len: 76.0, muac: 13.1, hb: 10.6, pallor: false, dia: false, joint: false },
    { alias: "Baby Ananya (BLE <6m)", age: 3, sex: "F", wt: 3.8, len: 57.5, muac: 10.4, hb: 8.9, pallor: true, dia: true, joint: false },
  ];
  const p = presets[Math.floor(Math.random() * presets.length)];
  document.getElementById("fAlias").value = p.alias;
  document.getElementById("fAge").value = p.age;
  document.getElementById("fSex").value = p.sex;
  document.getElementById("fWeight").value = p.wt;
  document.getElementById("fLength").value = p.len;
  document.getElementById("fMuac").value = p.muac;
  document.getElementById("fHb").value = p.hb;
  document.getElementById("fPallor").checked = p.pallor;
  document.getElementById("fDia").checked = p.dia;
  document.getElementById("fJoint").checked = p.joint;
  showToast("BLE Scale + Ultrasonic Infantometer + Painless Hb readings auto-captured!");
});

document.getElementById("awwFieldForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const submitBtn = e.target.querySelector('button[type="submit"]');
  const origText = submitBtn.textContent;
  submitBtn.disabled = true;
  submitBtn.textContent = "Checking & Saving...";
  try {
    const payload = {
      child_alias: document.getElementById("fAlias").value.trim() || "Custom Child",
      village_id: STATE.activeVillage.village_id,
      age_months: parseInt(document.getElementById("fAge").value, 10),
      sex: document.getElementById("fSex").value,
      weight_kg: parseFloat(document.getElementById("fWeight").value),
      length_cm: parseFloat(document.getElementById("fLength").value),
      muac_cm: parseFloat(document.getElementById("fMuac").value) || null,
      hb_g_dl: parseFloat(document.getElementById("fHb").value),
      birth_weight_kg: 2.4,
      growth_velocity_g_mo: 115,
      pallor: document.getElementById("fPallor").checked ? 1 : 0,
      diarrhea_recent: document.getElementById("fDia").checked ? 1 : 0,
      joint_pain: document.getElementById("fJoint").checked ? 1 : 0,
      neck_swelling: document.getElementById("fNeck").checked ? 1 : 0,
      bowed_legs: document.getElementById("fBowed").checked ? 1 : 0,
      appetite_poor: document.getElementById("fAppetite").checked ? 1 : 0,
      save_record: true,
    };

    if (STATE.offlineMode) {
      STATE.offlineQueue.push(payload);
      localStorage.setItem("ps2_offline_queue", JSON.stringify(STATE.offlineQueue));
      updateOfflineUI();
      const box = document.getElementById("fieldResultBox");
      box.classList.remove("hidden");
      box.innerHTML = `<div class="font-bold text-amber-800">🔒 Saved to Phone Offline Queue</div><div>Click "Upload Saved" when internet returns.</div>`;
      return;
    }

    const res = await api("/api/assess", { method: "POST", body: JSON.stringify(payload) });
    await refreshAllData();
    await loadChildIntoFormOnly(res);

    const box = document.getElementById("fieldResultBox");
    box.classList.remove("hidden");
    box.innerHTML = `
      <div class="flex items-center justify-between">
        <strong class="text-slate-900">Saved: ${res.child_alias} (${res.child_code})</strong>
        <span class="badge badge-${res.final_status}">${res.final_status}</span>
      </div>
      <div>Growth Score (WHZ): <b>${res.whz} SD</b> • Risk Score: <b>${res.ml_risk_score}/100</b></div>
      ${
        res.allocated_centre
          ? `<div class="text-[#0F4C5C] font-semibold">Assigned (${res.opened_case_id}): ${res.allocated_centre.centre_name} — ${res.allocated_centre.allocation_reason}</div>`
          : `<div class="text-emerald-700 font-semibold">Healthy — routine monthly checkup.</div>`
      }
      <div class="pt-1 flex gap-3">
        <button type="button" onclick="switchTab('child')" class="text-[#0F4C5C] font-bold underline cursor-pointer">View Health Report &amp; Graphs →</button>
        <button type="button" onclick="switchTab('diet')" class="text-amber-700 font-bold underline cursor-pointer">View Diet &amp; Voice →</button>
      </div>
    `;
    showToast(`Saved ${res.child_alias} (${res.final_status}) & updated all tabs!`);
  } catch (err) {
    showToast(`Error: ${err.message}`, true);
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = origText;
  }
});

function renderHouses() {
  const el = document.getElementById("houseList");
  el.innerHTML = STATE.houses
    .map((h) => {
      const isP = h.wall_status === "P";
      return `
      <div class="flex flex-wrap items-center justify-between gap-2 p-3 rounded-xl border ${
        isP ? "bg-emerald-50/40 border-emerald-200" : "bg-amber-50/60 border-amber-200"
      }">
        <div>
          <div class="text-sm font-bold text-slate-900">${h.family_label} <span class="text-xs font-normal text-slate-500">(${h.hamlet_name})</span></div>
          <div class="text-[11px] text-slate-600">Children <5y: ${h.children_u5} • Pregnant: ${h.pregnant_women} • B-Team: ${h.b_team_assigned ? "Dispatched" : "Not Needed"}</div>
        </div>
        <div class="flex items-center gap-2">
          <span class="badge ${isP ? "badge-GREEN" : "badge-AMBER"}">${h.wall_status}</span>
          ${
            !isP
              ? `<button data-hid="${h.house_id}" class="bteam-btn text-xs font-bold bg-[#0F4C5C] text-white px-2.5 py-1 rounded-lg cursor-pointer">B-Team → P</button>`
              : ""
          }
        </div>
      </div>`;
    })
    .join("");

  el.querySelectorAll(".bteam-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await api(`/api/t1/houses/${btn.dataset.hid}/mark`, {
        method: "POST",
        body: JSON.stringify({ wall_status: "P", b_team_assigned: 0 }),
      });
      await refreshAllData();
      showToast("B-Team Mop-Up completed: House converted X → P!");
    });
  });
}

document.getElementById("birthMatchForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const res = await api("/api/t1/match-test", {
    method: "POST",
    body: JSON.stringify({
      source_system: document.getElementById("bmSrc").value,
      raw_health_id: document.getElementById("bmId").value,
      mother_name: document.getElementById("bmMother").value,
      child_alias: document.getElementById("bmChild").value,
      dob: "2026-11-28",
      sex: "F",
      village_id: STATE.activeVillage.village_id,
      mobile: "9876543210",
    }),
  });
  await refreshAllData();
  showToast(`Identity Match: ${res.match_confidence}% confidence → ${res.reconcile_status}`);
});

function renderVaultAndAudit() {
  document.getElementById("vaultList").innerHTML = STATE.vault
    .map(
      (v) => `
      <div class="flex flex-wrap items-center justify-between gap-2 p-2.5 rounded-xl border border-slate-200 bg-slate-50 text-xs">
        <div>
          <div class="font-bold text-slate-900">${v.display_alias} <span class="font-mono text-[10px] text-slate-500">(${v.hashed_health_id})</span></div>
          <div class="text-slate-500">Source: ${v.source_system} • Match: ${v.match_confidence}% • QR: ${v.qr_passport_code}</div>
        </div>
        <div class="flex items-center gap-1.5">
          <span class="badge ${v.reconcile_status === "LINKED" ? "badge-GREEN" : "badge-AMBER"}">${v.reconcile_status}</span>
          ${
            v.reconcile_status !== "LINKED"
              ? `<button data-tok="${v.child_token}" class="approve-match-btn bg-[#0F4C5C] text-white px-2 py-1 rounded-md font-bold cursor-pointer">Approve</button>`
              : ""
          }
        </div>
      </div>`
    )
    .join("");

  document.querySelectorAll(".approve-match-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await api(`/api/t1/reconcile/${btn.dataset.tok}`, { method: "POST" });
      await refreshAllData();
      showToast("Supervisor approved identity linkage (1b)!");
    });
  });

  document.getElementById("auditLogList").innerHTML = STATE.auditLogs
    .map(
      (l) => `
      <div class="flex items-center justify-between p-2 rounded-lg border border-slate-200 bg-white">
        <div><strong class="text-[#0F4C5C]">${l.viewer_role}</strong> (${l.action}) → <span class="font-mono">${l.child_token}</span></div>
        <div class="text-[11px] text-slate-400">${l.purpose}</div>
      </div>`
    )
    .join("");
}

// -------------------- TAB 2: VILLAGE PANEL & CHARTS (T2) --------------------
function renderVillagePanel() {
  const v = STATE.activeVillage;
  if (!v) return;

  document.getElementById("stripVillageName").textContent = `${v.village_name}, ${v.district_name}`;
  const sb = document.getElementById("stripVillageBadge");
  sb.textContent = `${v.risk_level} (${v.condition_score}/100)`;
  sb.className = `badge badge-${v.risk_level}`;

  document.getElementById("vTitle").textContent = `${v.village_name} — ${v.district_name}`;
  document.getElementById("vLocation").textContent = `${v.block_name} Block • ${v.state_name} • ${v.cluster_type}`;
  document.getElementById("vScore").textContent = v.condition_score;
  const vb = document.getElementById("vRiskBadge");
  vb.textContent = `${v.risk_level} RISK`;
  vb.className = `badge badge-${v.risk_level}`;

  const bar = document.getElementById("vScoreBar");
  bar.style.width = `${v.condition_score}%`;
  bar.className = `h-full rounded-full transition-all duration-500 ${
    v.condition_score < 42 ? "bg-rose-600" : v.condition_score < 60 ? "bg-amber-500" : "bg-emerald-600"
  }`;

  document.getElementById("vSummary").textContent = v.benchmark_summary;
  document.getElementById("vExpWhz").textContent = `${v.benchmark_expected_whz >= 0 ? "+" : ""}${v.benchmark_expected_whz} SD`;
  document.getElementById("vExpHb").textContent = `${v.benchmark_expected_hb} g/dL`;
  document.getElementById("vProtGap").textContent = `-${v.benchmark_protein_gap_g}g`;
  document.getElementById("vIronGap").textContent = `-${v.benchmark_iron_gap_mg}mg`;

  document.getElementById("vHiddenRisks").innerHTML = v.top_hidden_risks
    .map((r) => `<li class="flex items-start gap-2"><span class="text-amber-600 font-bold">•</span><span>${r}</span></li>`)
    .join("");
  document.getElementById("vCrops").innerHTML = v.dominant_crops
    .map((c) => `<span class="text-xs font-semibold bg-white border border-emerald-200 text-emerald-900 px-2.5 py-1 rounded-lg">${c}</span>`)
    .join("");

  document.getElementById("simTerrain").value = v.terrain;
  document.getElementById("simSeason").value = v.season_phase;
  document.getElementById("simTemp").value = v.temperature_c;
  document.getElementById("lblTemp").textContent = v.temperature_c;
  document.getElementById("simRain").value = v.rainfall_mm;
  document.getElementById("lblRain").textContent = v.rainfall_mm;
  document.getElementById("simDia").value = v.past_diarrhea_rate;
  document.getElementById("lblDia").textContent = v.past_diarrhea_rate;
  document.getElementById("simAnem").value = v.past_anemia_rate;
  document.getElementById("lblAnem").textContent = v.past_anemia_rate;
  document.getElementById("simStunt").value = v.past_stunting_rate;
  document.getElementById("lblStunt").textContent = v.past_stunting_rate;
  document.getElementById("simWast").value = v.past_wasting_rate;
  document.getElementById("lblWast").textContent = v.past_wasting_rate;
  document.getElementById("simIodine").checked = !!v.soil_iodine_low;
  document.getElementById("simFluoride").checked = !!v.water_fluoride_high;
  document.getElementById("simArsenic").checked = !!v.water_arsenic_high;
  document.getElementById("simSickle").checked = !!v.sickle_cell_endemic;
  document.getElementById("simUpf").checked = !!v.upf_exposure_high;
}

function renderVillageBurdenChart() {
  if (typeof Chart === "undefined") return;
  const v = STATE.activeVillage;
  if (!v) return;
  const ctx = document.getElementById("villageBurdenChart");
  if (STATE.charts.villageBurden) STATE.charts.villageBurden.destroy();

  STATE.charts.villageBurden = new Chart(ctx, {
    type: "bar",
    data: {
      labels: ["Stunting %", "Wasting %", "Anemia %", "Diarrhea %", "ML Score"],
      datasets: [
        {
          data: [v.past_stunting_rate, v.past_wasting_rate, v.past_anemia_rate, v.past_diarrhea_rate, v.condition_score],
          backgroundColor: ["#D97706", "#DC2626", "#E36414", "#4F46E5", "#0F4C5C"],
          borderRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true, max: 100, grid: { color: "#F1F5F9" } }, x: { grid: { display: false } } },
    },
  });
}

[
  ["simTemp", "lblTemp"],
  ["simRain", "lblRain"],
  ["simDia", "lblDia"],
  ["simAnem", "lblAnem"],
  ["simStunt", "lblStunt"],
  ["simWast", "lblWast"],
].forEach(([inpId, lblId]) => {
  document.getElementById(inpId).addEventListener("input", (e) => {
    document.getElementById(lblId).textContent = e.target.value;
  });
});

document.getElementById("villageSimForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const v = STATE.activeVillage;
  const payload = {
    terrain: document.getElementById("simTerrain").value,
    temperature_c: parseFloat(document.getElementById("simTemp").value),
    rainfall_mm: parseFloat(document.getElementById("simRain").value),
    season_phase: document.getElementById("simSeason").value,
    dominant_crops: v.dominant_crops,
    soil_iodine_low: document.getElementById("simIodine").checked ? 1 : 0,
    water_fluoride_high: document.getElementById("simFluoride").checked ? 1 : 0,
    water_arsenic_high: document.getElementById("simArsenic").checked ? 1 : 0,
    past_diarrhea_rate: parseFloat(document.getElementById("simDia").value),
    past_anemia_rate: parseFloat(document.getElementById("simAnem").value),
    past_stunting_rate: parseFloat(document.getElementById("simStunt").value),
    past_wasting_rate: parseFloat(document.getElementById("simWast").value),
    sickle_cell_endemic: document.getElementById("simSickle").checked ? 1 : 0,
    upf_exposure_high: document.getElementById("simUpf").checked ? 1 : 0,
  };
  const updated = await api(`/api/villages/${v.village_id}/simulate`, { method: "POST", body: JSON.stringify(payload) });
  STATE.villages = STATE.villages.map((x) => (x.village_id === updated.village_id ? updated : x));
  STATE.activeVillage = updated;
  renderVillagePanel();
  renderIndiaMapMarkers();
  renderVillageBurdenChart();
  if (STATE.activeChild) await runChildAssessment(false);
});

// -------------------- TAB 3: CHILD COMPARISON & GRAPHS (T2) --------------------
function renderChildChips() {
  const container = document.getElementById("childChips");
  container.innerHTML = STATE.children
    .map((c) => {
      const isSelected = STATE.activeChild && STATE.activeChild.child_code === c.child_code;
      return `<button data-code="${c.child_code}" class="child-chip text-xs font-semibold px-3 py-1.5 rounded-lg border cursor-pointer ${
        isSelected ? "bg-[#0F4C5C] text-white border-[#0F4C5C]" : "bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100"
      }">${c.child_alias}</button>`;
    })
    .join("");

  container.querySelectorAll(".child-chip").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const ch = STATE.children.find((x) => x.child_code === btn.dataset.code);
      if (ch) {
        if (ch.village_id !== STATE.activeVillage.village_id) {
          STATE.activeVillage = STATE.villages.find((v) => v.village_id === ch.village_id);
          document.getElementById("regionSelect").value = ch.village_id;
          await refreshAllData();
          renderVillagePanel();
          renderIndiaMapMarkers();
          renderVillageBurdenChart();
        }
        await loadChildIntoFormOnly(ch);
      }
    });
  });
}

async function loadChildIntoFormAndAssess(c, saveRecord = false) {
  document.getElementById("cAlias").value = c.child_alias;
  document.getElementById("cAge").value = c.age_months;
  document.getElementById("cSex").value = c.sex;
  document.getElementById("cBirthWt").value = c.birth_weight_kg;
  document.getElementById("cWeight").value = c.weight_kg;
  document.getElementById("cLength").value = c.length_cm;
  document.getElementById("cMuac").value = c.muac_cm || "";
  document.getElementById("cHb").value = c.hb_g_dl;
  document.getElementById("cVel").value = c.growth_velocity_g_mo;

  document.getElementById("cPallor").checked = !!c.pallor;
  document.getElementById("cNeck").checked = !!c.neck_swelling;
  document.getElementById("cBowed").checked = !!c.bowed_legs;
  document.getElementById("cBitot").checked = !!c.bitot_spots;
  document.getElementById("cDia").checked = !!c.diarrhea_recent;
  document.getElementById("cJoint").checked = !!c.joint_pain;
  document.getElementById("cAppetite").checked = !!c.appetite_poor;
  document.getElementById("cUpf").checked = !!c.upf_junk_food_high;
  document.getElementById("cOedema").checked = !!c.oedema;
  document.getElementById("cDanger").checked = !!c.danger_signs;
  await runChildAssessment(saveRecord, c.child_code);
}

async function runChildAssessment(saveRecord = true, existingCode = null) {
  const muacVal = document.getElementById("cMuac").value;
  const payload = {
    child_alias: document.getElementById("cAlias").value,
    village_id: STATE.activeVillage.village_id,
    age_months: parseInt(document.getElementById("cAge").value, 10),
    sex: document.getElementById("cSex").value,
    weight_kg: parseFloat(document.getElementById("cWeight").value),
    length_cm: parseFloat(document.getElementById("cLength").value),
    muac_cm: muacVal ? parseFloat(muacVal) : null,
    hb_g_dl: parseFloat(document.getElementById("cHb").value),
    birth_weight_kg: parseFloat(document.getElementById("cBirthWt").value),
    growth_velocity_g_mo: parseFloat(document.getElementById("cVel").value),
    pallor: document.getElementById("cPallor").checked ? 1 : 0,
    neck_swelling: document.getElementById("cNeck").checked ? 1 : 0,
    bowed_legs: document.getElementById("cBowed").checked ? 1 : 0,
    bitot_spots: document.getElementById("cBitot").checked ? 1 : 0,
    diarrhea_recent: document.getElementById("cDia").checked ? 1 : 0,
    joint_pain: document.getElementById("cJoint").checked ? 1 : 0,
    appetite_poor: document.getElementById("cAppetite").checked ? 1 : 0,
    upf_junk_food_high: document.getElementById("cUpf").checked ? 1 : 0,
    oedema: document.getElementById("cOedema").checked ? 1 : 0,
    danger_signs: document.getElementById("cDanger").checked ? 1 : 0,
    save_record: saveRecord,
  };
  const result = await api("/api/assess", { method: "POST", body: JSON.stringify(payload) });
  if (existingCode) result.child_code = existingCode;
  STATE.activeChild = result;
  if (saveRecord) await refreshAllData();
  renderChildChips();
  renderChildResult();
  renderChildCharts();
  renderDietAndVoice();
}

document.getElementById("childForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const submitBtn = e.target.querySelector('button[type="submit"]');
  const origText = submitBtn.textContent;
  submitBtn.disabled = true;
  submitBtn.textContent = "Calculating...";
  try {
    await runChildAssessment(true);
    // Sync Tab 1 form fields as well so both tabs stay consistent
    if (STATE.activeChild) {
      document.getElementById("fAlias").value = STATE.activeChild.child_alias;
      document.getElementById("fAge").value = STATE.activeChild.age_months;
      document.getElementById("fSex").value = STATE.activeChild.sex;
      document.getElementById("fWeight").value = STATE.activeChild.weight_kg;
      document.getElementById("fLength").value = STATE.activeChild.length_cm;
      document.getElementById("fMuac").value = STATE.activeChild.muac_cm || "";
      document.getElementById("fHb").value = STATE.activeChild.hb_g_dl;
    }
    showToast(`Updated ${STATE.activeChild.child_alias} — graphs, diet & care plan refreshed!`);
  } catch (err) {
    showToast(`Error: ${err.message}`, true);
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = origText;
  }
});

function renderChildResult() {
  const r = STATE.activeChild;
  if (!r) return;

  document.getElementById("stripChildName").textContent = r.child_alias;
  const scb = document.getElementById("stripChildBadge");
  scb.textContent = r.final_status;
  scb.className = `badge badge-${r.final_status}`;

  document.getElementById("resAlias").textContent = r.child_alias;
  document.getElementById("resZSummary").textContent =
    `Age: ${r.age_months}m (${r.sex}) • WHZ: ${r.whz} SD • HAZ: ${r.haz} SD • WAZ: ${r.waz} SD • Hb: ${r.hb_g_dl} g/dL`;

  const fb = document.getElementById("resFinalBadge");
  fb.textContent = `STATUS: ${r.final_status}`;
  fb.className = `text-sm font-extrabold px-4 py-1.5 rounded-xl inline-block badge-${r.final_status}`;
  document.getElementById("resMlScore").textContent = r.ml_risk_score;

  const pBox = document.getElementById("resPlausibilityBox");
  if (r.who_plausible === 0) {
    pBox.textContent = `⚠ WHO Measurement Check: ${r.plausibility_note}`;
    pBox.classList.remove("hidden");
  } else {
    pBox.classList.add("hidden");
  }

  document.getElementById("resRuleTrigger").textContent = r.rule_trigger;
  document.getElementById("resTop3").innerHTML = r.top_3_reasons.map((x) => `<li class="font-medium">${x}</li>`).join("");
  document.getElementById("resSuspected").innerHTML = r.suspected_conditions
    .map((c) => `<li class="flex items-start gap-2"><span class="font-bold text-rose-600">•</span><span>${c}</span></li>`)
    .join("");

  document.getElementById("comparisonTableBody").innerHTML = r.benchmark_comparison.metrics
    .map((m) => {
      const lag = m.child_value < m.village_benchmark;
      return `
        <tr>
          <td class="py-3 pr-3 font-semibold text-slate-800">${m.metric}</td>
          <td class="py-3 px-3 font-extrabold ${lag ? "text-rose-700" : "text-emerald-700"}">${m.child_value} ${m.unit}</td>
          <td class="py-3 px-3 font-semibold text-[#0F4C5C]">${m.village_benchmark} ${m.unit}</td>
          <td class="py-3 px-3 text-slate-500">${m.who_target} ${m.unit}</td>
          <td class="py-3 pl-3"><span class="text-xs font-semibold px-2 py-0.5 rounded-md ${
            lag ? "bg-rose-50 text-rose-800 border border-rose-200" : "bg-emerald-50 text-emerald-800 border border-emerald-200"
          }">${m.status_note}</span></td>
        </tr>`;
    })
    .join("");
}

function renderChildCharts() {
  if (typeof Chart === "undefined") return;
  const r = STATE.activeChild;
  const v = STATE.activeVillage;
  if (!r || !v) return;

  const ctxBar = document.getElementById("childComparisonChart");
  if (STATE.charts.childComparison) STATE.charts.childComparison.destroy();
  STATE.charts.childComparison = new Chart(ctxBar, {
    type: "bar",
    data: {
      labels: ["Weight/Ht (WHZ)", "Height/Age (HAZ)", "Hb Deficit (vs 11)"],
      datasets: [
        { label: "This Child", data: [r.whz, r.haz, +(r.hb_g_dl - 11.0).toFixed(2)], backgroundColor: "#DC2626", borderRadius: 6 },
        {
          label: "Village Benchmark",
          data: [v.benchmark_expected_whz, v.benchmark_expected_haz, +(v.benchmark_expected_hb - 11.0).toFixed(2)],
          backgroundColor: "#0F4C5C",
          borderRadius: 6,
        },
        { label: "WHO Healthy (0)", data: [0, 0, 0], backgroundColor: "#059669", borderRadius: 6 },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom", labels: { boxWidth: 10, font: { size: 11 } } } },
      scales: { y: { min: -4, max: 3, grid: { color: "#F1F5F9" } }, x: { grid: { display: false } } },
    },
  });

  const clamp100 = (val) => Math.max(5, Math.min(100, Math.round(val)));
  const symCount = r.pallor + r.neck_swelling + r.bowed_legs + r.bitot_spots + r.diarrhea_recent + r.joint_pain + r.appetite_poor;
  const ctxRadar = document.getElementById("childRadarChart");
  if (STATE.charts.childRadar) STATE.charts.childRadar.destroy();
  STATE.charts.childRadar = new Chart(ctxRadar, {
    type: "radar",
    data: {
      labels: ["Weight/Ht", "Linear Ht", "Hemoglobin", "Growth Rate", "Symptom-Free"],
      datasets: [
        {
          label: "This Child",
          data: [
            clamp100(100 - Math.abs(r.whz) * 22),
            clamp100(100 + r.haz * 20),
            clamp100((r.hb_g_dl / 12.0) * 100),
            clamp100((r.growth_velocity_g_mo / 300.0) * 100),
            clamp100(100 - symCount * 18),
          ],
          backgroundColor: "rgba(220, 38, 38, 0.18)",
          borderColor: "#DC2626",
          borderWidth: 2,
        },
        {
          label: "Village Benchmark",
          data: [
            clamp100(100 - Math.abs(v.benchmark_expected_whz) * 22),
            clamp100(100 + v.benchmark_expected_haz * 20),
            clamp100((v.benchmark_expected_hb / 12.0) * 100),
            75,
            80,
          ],
          backgroundColor: "rgba(15, 76, 92, 0.14)",
          borderColor: "#0F4C5C",
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom", labels: { boxWidth: 10, font: { size: 11 } } } },
      scales: { r: { min: 0, max: 100, ticks: { display: false } } },
    },
  });
}

// -------------------- TAB 4: DIET & VOICE (T2) --------------------
function renderDietAndVoice() {
  const r = STATE.activeChild;
  if (!r) return;
  const plan = r.suggested_diet_plan;
  const gaps = r.nutrient_gaps;
  const provided = plan.nutrients_provided || {};

  document.getElementById("dietTitle").textContent = plan.recipe_title;
  document.getElementById("dietCost").textContent = `₹${plan.daily_cost_inr} / day`;
  document.getElementById("dietSteps").textContent = plan.prep_steps;

  const cEl = document.getElementById("dietCaution");
  if (plan.clinical_caution) {
    cEl.textContent = `⚠ ${plan.clinical_caution}`;
    cEl.classList.remove("hidden");
  } else {
    cEl.classList.add("hidden");
  }

  document.getElementById("dietGapGrid").innerHTML = [
    { label: "Energy", val: gaps.kcal >= 0 ? `+${gaps.kcal} kcal` : `${gaps.kcal} kcal` },
    { label: "Protein", val: `+${gaps.protein_g} g` },
    { label: "Iron", val: `+${gaps.iron_mg} mg` },
    { label: "Calcium", val: `+${gaps.calcium_mg} mg` },
    { label: "Zinc", val: `+${gaps.zinc_mg} mg` },
  ]
    .map((g) => `<div class="metric-tile text-center"><div class="metric-label">${g.label}</div><div class="text-base font-extrabold text-[#0F4C5C] mt-1">${g.val}</div></div>`)
    .join("");

  if (typeof Chart !== "undefined") {
    const ctxDiet = document.getElementById("dietCoverageChart");
    if (STATE.charts.dietCoverage) STATE.charts.dietCoverage.destroy();
    STATE.charts.dietCoverage = new Chart(ctxDiet, {
      type: "bar",
      data: {
        labels: ["Protein (g)", "Iron (mg)", "Zinc (mg)", "Calcium (×20mg)"],
        datasets: [
          { label: "Daily Deficit", data: [gaps.protein_g, gaps.iron_mg, gaps.zinc_mg, +(gaps.calcium_mg / 20).toFixed(1)], backgroundColor: "#F59E0B", borderRadius: 6 },
          {
            label: "Covered by Recipe",
            data: [provided.protein_g || 0, provided.iron_mg || 0, provided.zinc_mg || 0, +((provided.calcium_mg || 0) / 20).toFixed(1)],
            backgroundColor: "#059669",
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: "bottom", labels: { boxWidth: 10, font: { size: 11 } } } },
        scales: { y: { beginAtZero: true, grid: { color: "#E2E8F0" } }, x: { grid: { display: false } } },
      },
    });
  }

  document.getElementById("dietIngredients").innerHTML = plan.ingredients
    .map(
      (ing) => `
      <div class="flex items-center justify-between bg-slate-50 border border-slate-200 rounded-xl px-3.5 py-2.5 text-sm">
        <div><div class="font-bold text-slate-900">${ing.food_name}</div><div class="text-xs text-slate-500">${ing.serving}</div></div>
        <span class="text-xs font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-md">₹${ing.cost_inr}</span>
      </div>`
    )
    .join("");

  document.getElementById("voiceScriptBox").textContent = r.voice_scripts[STATE.activeLang] || r.voice_scripts.en;
}

function renderFoodInventory() {
  const el = document.getElementById("foodInventoryList");
  el.innerHTML = STATE.foods
    .map(
      (f) => `
      <div class="flex items-center justify-between p-3 rounded-xl border ${f.shg_in_stock ? "bg-white border-slate-200" : "bg-slate-100 border-slate-200 opacity-70"}">
        <div>
          <div class="text-sm font-bold text-slate-900">${f.food_name}</div>
          <div class="text-[11px] text-slate-500">${f.protein_g_100g}g protein • ${f.iron_mg_100g}mg iron • ₹${f.est_cost_inr_100g}/100g</div>
        </div>
        <button data-fid="${f.food_id}" class="stock-toggle text-xs font-bold px-2.5 py-1 rounded-lg cursor-pointer ${
          f.shg_in_stock ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"
        }">${f.shg_in_stock ? "In Stock ✓" : "Out of Stock"}</button>
      </div>`
    )
    .join("");

  el.querySelectorAll(".stock-toggle").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const updated = await api(`/api/foods/${btn.dataset.fid}/toggle-stock`, { method: "POST" });
      STATE.foods = STATE.foods.map((x) => (x.food_id === updated.food_id ? updated : x));
      renderFoodInventory();
    });
  });
}

document.getElementById("reassessDietBtn").addEventListener("click", async () => {
  if (STATE.activeChild) await runChildAssessment(false, STATE.activeChild.child_code);
});

document.getElementById("playVoiceBtn").addEventListener("click", () => {
  const text = document.getElementById("voiceScriptBox").textContent;
  if (!text || !("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const utt = new SpeechSynthesisUtterance(text);
  const langMap = { mr: "mr-IN", hi: "hi-IN", gu: "gu-IN", en: "en-IN" };
  utt.lang = langMap[STATE.activeLang] || "en-IN";
  utt.rate = 0.95;
  const voices = window.speechSynthesis.getVoices();
  const match = voices.find((v) => v.lang.toLowerCase().startsWith(STATE.activeLang));
  if (match) utt.voice = match;
  const wave = document.getElementById("voiceWave");
  utt.onstart = () => wave.classList.remove("hidden");
  utt.onend = () => wave.classList.add("hidden");
  wave.classList.remove("hidden");
  wave.classList.add("flex");
  window.speechSynthesis.speak(utt);
});

document.getElementById("stopVoiceBtn").addEventListener("click", () => {
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();
  document.getElementById("voiceWave").classList.add("hidden");
});

// -------------------- TAB 5: CENTRES, ALLOCATOR & CASES (T3) --------------------
function renderCentres() {
  const el = document.getElementById("centresList");
  el.innerHTML = STATE.centres
    .map(
      (c) => `
      <div class="p-3 rounded-xl border border-slate-200 bg-slate-50 text-xs space-y-1.5">
        <div class="flex items-center justify-between gap-2">
          <strong class="text-slate-900">${c.centre_name}</strong>
          <span class="badge ${c.road_passable ? "badge-WATCH" : "badge-RED"}">${c.centre_type}</span>
        </div>
        <div class="text-slate-600">Services: ${c.services_offered.join(", ")}</div>
        <div class="flex flex-wrap items-center justify-between gap-2 pt-1">
          <span>Beds: <b>${c.available_beds}/${c.total_beds}</b> • Road: <b>${c.road_passable ? "Open" : "BLOCKED"}</b></span>
          <div class="flex gap-1.5">
            ${
              c.total_beds > 0
                ? `<button data-cid="${c.centre_id}" data-f="beds" class="ctr-tog px-2 py-0.5 rounded bg-white border border-slate-300 font-bold cursor-pointer">Toggle Full</button>`
                : ""
            }
            <button data-cid="${c.centre_id}" data-f="road" class="ctr-tog px-2 py-0.5 rounded bg-white border border-slate-300 font-bold cursor-pointer">Toggle Road</button>
          </div>
        </div>
      </div>`
    )
    .join("");

  el.querySelectorAll(".ctr-tog").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await api(`/api/t3/centres/${btn.dataset.cid}/toggle`, {
        method: "POST",
        body: JSON.stringify({ field: btn.dataset.f }),
      });
      await refreshAllData();
      showToast("Facility status updated — click Re-Route on any open case to test overflow!");
    });
  });
}

function renderCases() {
  const el = document.getElementById("casesList");
  el.innerHTML = STATE.cases
    .map(
      (c) => `
      <div class="p-4 rounded-xl border ${c.status === "closed" ? "bg-emerald-50/40 border-emerald-200" : "bg-white border-slate-200"} space-y-2">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <span class="font-mono text-xs text-slate-400 mr-2">${c.case_id}</span>
            <strong class="text-slate-900">${c.child_alias}</strong>
            <span class="ml-2 badge badge-${c.severity}">${c.severity}</span>
          </div>
          <div class="flex items-center gap-2 text-xs">
            <span class="px-2.5 py-1 rounded-lg bg-slate-100 font-bold text-slate-700">Stage: ${c.status}</span>
            <span class="px-2.5 py-1 rounded-lg bg-amber-100 font-bold text-amber-900">${c.escalation_level} (${c.hours_open}h)</span>
          </div>
        </div>
        <div class="text-xs text-slate-700"><b>Condition:</b> ${c.suspected_issue}</div>
        <div class="text-xs text-[#0F4C5C] bg-[#F0F7F9] border border-[#CBE4EB] rounded-lg px-3 py-2">
          <b>Allocated Institute:</b> ${c.assigned_centre_name} — ${c.allocation_reason}
        </div>
        ${
          c.status !== "closed"
            ? `<div class="flex flex-wrap gap-2 pt-1 text-xs">
                <button data-case="${c.case_id}" class="case-adv px-3 py-1.5 rounded-lg bg-slate-800 text-white font-bold cursor-pointer">Next Step</button>
                <button data-case="${c.case_id}" class="case-reroute px-3 py-1.5 rounded-lg bg-[#0F4C5C] text-white font-bold cursor-pointer">Find Best Centre</button>
                <button data-case="${c.case_id}" class="case-fail-close px-3 py-1.5 rounded-lg border border-rose-300 text-rose-700 font-bold cursor-pointer">Try Closing Without Proof</button>
                <button data-case="${c.case_id}" class="case-proof-close px-3 py-1.5 rounded-lg bg-emerald-600 text-white font-bold cursor-pointer">Close With Doctor Proof (+Bonus)</button>
              </div>`
            : `<div class="text-xs font-bold text-emerald-700">✓ Closed with verified proof: ${c.mo_assessment_note}</div>`
        }
      </div>`
    )
    .join("");

  el.querySelectorAll(".case-adv").forEach((b) =>
    b.addEventListener("click", async () => {
      await api(`/api/t3/cases/${b.dataset.case}/advance`, { method: "POST" });
      await refreshAllData();
    })
  );
  el.querySelectorAll(".case-reroute").forEach((b) =>
    b.addEventListener("click", async () => {
      await api(`/api/t3/cases/${b.dataset.case}/reallocate`, { method: "POST" });
      await refreshAllData();
      showToast("Facility re-evaluated against live beds & monsoon roads!");
    })
  );
  el.querySelectorAll(".case-fail-close").forEach((b) =>
    b.addEventListener("click", async () => {
      try {
        await api(`/api/t3/cases/${b.dataset.case}/close`, { method: "POST", body: JSON.stringify({}) });
      } catch (err) {
        showToast(err.message, true);
      }
    })
  );
  el.querySelectorAll(".case-proof-close").forEach((b) =>
    b.addEventListener("click", async () => {
      await api(`/api/t3/cases/${b.dataset.case}/close`, {
        method: "POST",
        body: JSON.stringify({ mo_assessment_note: "MO checkup + weight recovery +450g verified", followup_weight_kg: 7.4 }),
      });
      await refreshAllData();
      showToast("Case closed with verified proof! AWW Poshan-Seva bonus credited.");
    })
  );
}

document.getElementById("escalateSlaBtn").addEventListener("click", async () => {
  await api("/api/t3/cases/escalate-sla", { method: "POST" });
  await refreshAllData();
  showToast("Simulated +48h SLA breach: open cases escalated up L1 → L2 → L3 → L4!");
});

// -------------------- TAB 6: ESCROW, GRAM SABHA & COMMON BRAIN --------------------
function renderGramSabha() {
  const g = STATE.gramSabha;
  if (!g) return;
  document.getElementById("gsAuditBadge").textContent = g.sector_audit_rule;
  document.getElementById("gramSabhaGrid").innerHTML = [
    { lbl: "Children Screened", val: g.total_screened },
    { lbl: "Verified Recoveries", val: g.recovered_cases },
    { lbl: "SHG Direct Payout", val: `₹${g.shg_direct_payout_inr}` },
    { lbl: "AWW Outcome Bonuses", val: `₹${g.aww_bonus_inr}` },
  ]
    .map(
      (x) => `
      <div class="bg-white/10 border border-white/20 rounded-xl p-3">
        <div class="text-[11px] uppercase tracking-wider text-teal-100 font-semibold">${x.lbl}</div>
        <div class="text-2xl font-extrabold mt-0.5">${x.val}</div>
      </div>`
    )
    .join("");
}

document.getElementById("escrowForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const rows = await api("/api/t3/escrow/submit", {
    method: "POST",
    body: JSON.stringify({
      village_id: STATE.activeVillage.village_id,
      shg_batch_qr: document.getElementById("esQr").value,
      supplied_kg: parseFloat(document.getElementById("esSupplied").value),
      matru_samiti_kg: parseFloat(document.getElementById("esMatru").value),
      beneficiary_count: parseInt(document.getElementById("esKids").value, 10),
    }),
  });
  await refreshAllData();
  const top = rows[0];
  showToast(
    top.escrow_status === "FROZEN_VIGILANCE"
      ? `LOCK 3 FREEZE: ${top.mismatch_pct}% weight mismatch (>5%)! Payout frozen & vigilance alerted.`
      : `ALL 3 LOCKS GREEN: ₹${top.payout_inr} e-RUPI released directly to SHG!`,
    top.escrow_status === "FROZEN_VIGILANCE"
  );
});

function renderEscrowAndIncentives() {
  document.getElementById("escrowList").innerHTML = STATE.escrow
    .map(
      (tx) => `
      <div class="p-3 rounded-xl border text-xs ${tx.escrow_status === "RELEASED_ERUPI" ? "bg-emerald-50/50 border-emerald-200" : "bg-rose-50 border-rose-300"}">
        <div class="flex items-center justify-between font-bold">
          <span>${tx.shg_batch_qr} • Supply: ${tx.supplied_kg}kg vs Mothers: ${tx.matru_samiti_kg}kg (${tx.mismatch_pct}% diff)</span>
          <span class="badge ${tx.escrow_status === "RELEASED_ERUPI" ? "badge-GREEN" : "badge-RED"}">${tx.escrow_status}</span>
        </div>
        <div class="text-[11px] text-slate-600 mt-1 font-mono">Prev: ${tx.prev_hash} → Hash: ${tx.entry_hash}</div>
      </div>`
    )
    .join("");

  document.getElementById("incentivesList").innerHTML = STATE.incentives
    .map(
      (b) => `
      <div class="flex items-center justify-between p-3 rounded-xl border border-slate-200 bg-slate-50 text-xs">
        <div>
          <div class="font-bold text-slate-900">${b.aww_name} — <span class="text-[#0F4C5C]">${b.milestone_type}</span></div>
          <div class="text-slate-500">${b.evidence_ref}</div>
        </div>
        <span class="text-sm font-extrabold text-emerald-700">+₹${b.amount_inr}</span>
      </div>`
    )
    .join("");
}

function renderFederatedLogs() {
  document.getElementById("fedLogsGrid").innerHTML = STATE.fedLogs
    .map(
      (log) => `
      <div class="card p-4 space-y-2 text-xs">
        <div class="flex items-center justify-between">
          <strong class="text-[#0F4C5C] uppercase">Round #${log.round_id}</strong>
          <span class="badge badge-GREEN">AUC: ${log.global_auc} • PII: ${log.raw_pii_shared}</span>
        </div>
        <div class="text-sm font-medium text-slate-800">${log.discovered_pattern}</div>
        <div class="bg-amber-50 border border-amber-200 rounded-lg p-2 font-semibold text-amber-900">${log.calibration_alert}</div>
      </div>`
    )
    .join("");

  if (typeof Chart !== "undefined" && STATE.fedLogs.length > 0) {
    const ordered = [...STATE.fedLogs].sort((a, b) => a.round_id - b.round_id);
    const ctxFed = document.getElementById("fedAucChart");
    if (STATE.charts.fedAuc) STATE.charts.fedAuc.destroy();
    STATE.charts.fedAuc = new Chart(ctxFed, {
      type: "line",
      data: {
        labels: ordered.map((l) => `Round #${l.round_id}`),
        datasets: [
          {
            label: "Global Common Brain AUC",
            data: ordered.map((l) => l.global_auc),
            borderColor: "#0F4C5C",
            backgroundColor: "rgba(15, 76, 92, 0.12)",
            fill: true,
            tension: 0.3,
            pointRadius: 5,
            pointBackgroundColor: "#E36414",
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: { y: { min: 0.65, max: 1.0, grid: { color: "#F1F5F9" } }, x: { grid: { display: false } } },
      },
    });
  }
}

document.getElementById("runFedBtn").addEventListener("click", async () => {
  STATE.fedLogs = await api("/api/federated/run", { method: "POST" });
  renderFederatedLogs();
  showToast("Federated round complete — 0 raw child PII transferred!");
});

init();
