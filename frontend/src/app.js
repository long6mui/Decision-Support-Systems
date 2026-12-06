/**
 * HUST CareerDSS v2.0 — Giao diện iOS Bento Widgets (6 Trang Chuyên biệt)
 * - Chế độ Sáng (Apple Daylight #F2F2F7) & Tối (iOS Dark Mode #1C1C1E)
 * - 4 Màu ngữ nghĩa cố định: C1 Kỹ năng (Blue), C2 Lương (Green), C3 Khoảng cách (Orange), C4 Hồ sơ (Indigo)
 * - 6 Trang độc lập: Tổng quan, Hồ sơ & Kỹ năng, Cân chỉnh AHP, Gợi ý Việc làm, Phòng Lab What-If, Chi tiết Toán học
 */

(function () {
  const API_BASE = "/api";
  const LOCAL_PROFILES_KEY = "hust_career_dss_custom_profiles_v2";
  const THEME_STORAGE_KEY = "hust_career_dss_ios_theme";

  const AHP_RATIOS = [9, 8, 7, 6, 5, 4, 3.5, 3, 2.5, 2, 1.5, 4 / 3];

  const ENGLISH_TIERS = [
    { tier: 1, label: "Bậc 1 — A1 (Cơ bản)" },
    { tier: 2, label: "Bậc 2 — A2 (TOEIC ~400)" },
    { tier: 3, label: "Bậc 3 — B1 (TOEIC 500–600 / Chuẩn đầu ra)" },
    { tier: 4, label: "Bậc 4 — B2 (TOEIC 650–780 / IELTS 6.0)" },
    { tier: 5, label: "Bậc 5 — C1 (TOEIC 800+ / IELTS 7.0+)" },
    { tier: 6, label: "Bậc 6 — C2 (IELTS 8.0+ / Thành thạo)" },
  ];

  const ALL_LEVELS = ["Intern", "Fresher", "Junior", "Management Trainee"];

  const CRIT_META = {
    C1: { tone: "tone-c1", dot: "var(--c1-color)", hex: "#007AFF", icon: "⚡", short: "Kỹ năng" },
    C2: { tone: "tone-c2", dot: "var(--c2-color)", hex: "#34C759", icon: "💰", short: "Lương" },
    C3: { tone: "tone-c3", dot: "var(--c3-color)", hex: "#FF9500", icon: "📍", short: "Khoảng cách" },
    C4: { tone: "tone-c4", dot: "var(--c4-color)", hex: "#5856D6", icon: "🎓", short: "Hồ sơ" },
  };

  const state = {
    theme: "light",
    apiConnected: false,
    snapshot: window.DSS_DB_SNAPSHOT || null,
    localCustomProfiles: [],
    activePage: "overview", // overview | profile | ahp | jobs | whatif | math
    isCreatingNew: false,
    saveStatusMessage: "",
    selectedProfileKey: "sample:1",
    student: null,
    constraints: {
      min_expected_salary: 12.0,
      max_radius_km: 25.0,
      preferred_work_mode: "Any",
      levels: [...ALL_LEVELS],
      allow_soft_mismatch: false,
    },
    legacyQuery: "",
    openSheet: null,
    sheetOpener: null,
    savingProfile: false,
    activeSkillCategory: "ALL",
    skillSearchText: "",
    activeAhpPreset: "default_40_30_20_10",
    ahpMatrix: null,
    dssResult: null,
    selectedJobId: null,
    whatIfAddedSkillIds: new Set(),
    whatIfEnglishTier: null,
    whatIfInternMonths: null,
    whatIfResult: null,
  };

  function clone(obj) {
    return JSON.parse(JSON.stringify(obj));
  }

  function escapeHtml(str) {
    return String(str === null || str === undefined ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function getInitials(name) {
    const clean = String(name || "SV").split("(")[0].trim();
    const parts = clean.split(/\s+/).filter(Boolean);
    if (parts.length === 0) return "SV";
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
  }

  function applyTheme(theme) {
    state.theme = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", state.theme);
    const metaTheme = document.querySelector('meta[name="theme-color"]');
    if (metaTheme) {
      metaTheme.setAttribute("content", state.theme === "dark" ? "#000000" : "#F2F2F7");
    }
    try {
      localStorage.setItem(THEME_STORAGE_KEY, state.theme);
    } catch (e) {
      // ignore
    }
  }

  function loadSavedPreferences() {
    try {
      const savedTheme = localStorage.getItem(THEME_STORAGE_KEY);
      if (savedTheme === "dark" || savedTheme === "light") {
        applyTheme(savedTheme);
      }
      const raw = localStorage.getItem(LOCAL_PROFILES_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) state.localCustomProfiles = parsed;
      }
    } catch (e) {
      state.localCustomProfiles = [];
    }
  }

  function saveLocalProfiles() {
    localStorage.setItem(LOCAL_PROFILES_KEY, JSON.stringify(state.localCustomProfiles));
  }

  function getAllAvailableProfiles() {
    const dbProfiles = (state.snapshot && state.snapshot.student_profiles) || [];
    if (state.apiConnected) {
      return dbProfiles.map((p) =>
        Object.assign({}, p, {
          _key: p.is_sample ? `sample:${p.id}` : `db:${p.id}`,
          _source: p.is_sample ? "sample" : "db",
        })
      );
    }
    const sampleOnly = dbProfiles
      .filter((p) => Number(p.is_sample) === 1)
      .map((p) => Object.assign({}, p, { _key: `sample:${p.id}`, _source: "sample" }));
    const localOnes = state.localCustomProfiles.map((p) =>
      Object.assign({}, p, { _key: `local:${p.local_id}`, _source: "local", is_sample: 0 })
    );
    return [...localOnes, ...sampleOnly];
  }

  async function checkBackendAndInit() {
    loadSavedPreferences();

    if (location.protocol !== "file:") {
      try {
        const [bootResp, jobsResp] = await Promise.all([
          fetch(`${API_BASE}/bootstrap`),
          fetch(`${API_BASE}/jobs`),
        ]);
        if (bootResp.ok && jobsResp.ok) {
          const [bootData, jobsData] = await Promise.all([bootResp.json(), jobsResp.json()]);
          state.snapshot = { ...state.snapshot, ...bootData, jobs: jobsData.jobs };
          state.apiConnected = true;
        }
      } catch {
        // Use the bundled catalog if the local server is unavailable.
      }
    }

    const profiles = getAllAvailableProfiles();
    const defaultProfile = profiles.find((p) => p._key === "sample:1") || profiles[0];
    if (!defaultProfile) {
      document.getElementById("dss-app-root").textContent = "Không tải được dữ liệu hồ sơ. Hãy tải lại trang.";
      return;
    }

    applyProfileToState(defaultProfile);
  }

  function applyProfileToState(prof) {
    state.isCreatingNew = false;
    state.saveStatusMessage = "";
    state.selectedProfileKey = prof._key;
    state.student = clone(prof);
    state.legacyQuery = "";
    state.skillSearchText = "";
    state.activeSkillCategory = "ALL";
    if (!Array.isArray(state.student.skill_ids)) {
      state.student.skill_ids = (state.student.skills || []).map((s) =>
        typeof s === "object" ? Number(s.skill_id) : Number(s)
      );
    }

    state.constraints = {
      min_expected_salary: Number(
        prof.min_expected_salary !== undefined ? prof.min_expected_salary : 10.0
      ),
      max_radius_km: Number(prof.max_radius_km !== undefined ? prof.max_radius_km : 25.0),
      preferred_work_mode: prof.preferred_work_mode || "Any",
      levels:
        Array.isArray(prof.preferred_levels) && prof.preferred_levels.length > 0
          ? [...prof.preferred_levels]
          : [...ALL_LEVELS],
      allow_soft_mismatch: false,
    };

    const presetKey = prof.persona_preset || "default_40_30_20_10";
    state.activeAhpPreset = state.snapshot.ahp_presets[presetKey]
      ? presetKey
      : "default_40_30_20_10";
    state.ahpMatrix = clone(state.snapshot.ahp_presets[state.activeAhpPreset].matrix);

    state.whatIfAddedSkillIds = new Set();
    state.whatIfEnglishTier = null;
    state.whatIfInternMonths = null;
    refreshDSS();
  }

  function openEmptyCreateProfileForm() {
    state.isCreatingNew = true;
    state.saveStatusMessage = "";
    state.selectedProfileKey = "new";
    state.activePage = "profile";
    state.legacyQuery = "";
    state.skillSearchText = "";
    state.activeSkillCategory = "ALL";

    const defaultWard =
      state.snapshot.wards.find((w) => w.code === "HN_BACH_MAI") ||
      state.snapshot.wards.find((w) => w.province_code === "HN") ||
      state.snapshot.wards[0];

    state.student = {
      id: null,
      local_id: null,
      is_sample: 0,
      student_code: "",
      full_name: "",
      major_code: "IT1",
      gpa: 3.2,
      english_tier: 3,
      english_cert: "",
      internship_months: 3,
      province_code: "HN", // Mặc định Thành phố Hà Nội
      ward_code: defaultWard.code,
      street_address: "",
      min_expected_salary: 10.0,
      max_radius_km: 25.0,
      preferred_work_mode: "Any",
      preferred_levels: [...ALL_LEVELS],
      career_goal: "",
      persona_preset: "default_40_30_20_10",
      skill_ids: [],
    };

    state.constraints = {
      min_expected_salary: 10.0,
      max_radius_km: 25.0,
      preferred_work_mode: "Any",
      levels: [...ALL_LEVELS],
      allow_soft_mismatch: false,
    };
    state.activeAhpPreset = "default_40_30_20_10";
    state.ahpMatrix = clone(state.snapshot.ahp_presets.default_40_30_20_10.matrix);
    state.whatIfAddedSkillIds = new Set();
    state.whatIfEnglishTier = null;
    state.whatIfInternMonths = null;

    refreshDSS();
    document.getElementById("inp-student-name")?.focus();
  }

  function syncFormInputsIntoState() {
    const nameEl = document.getElementById("inp-student-name");
    const codeEl = document.getElementById("inp-student-code");
    const certEl = document.getElementById("inp-eng-cert");
    const streetEl = document.getElementById("inp-street");
    const goalEl = document.getElementById("inp-goal");

    if (nameEl) state.student.full_name = nameEl.value;
    if (codeEl) state.student.student_code = codeEl.value;
    if (certEl) state.student.english_cert = certEl.value;
    if (streetEl) state.student.street_address = streetEl.value;
    if (goalEl) state.student.career_goal = goalEl.value;

    state.student.min_expected_salary = state.constraints.min_expected_salary;
    state.student.max_radius_km = state.constraints.max_radius_km;
    state.student.preferred_work_mode = state.constraints.preferred_work_mode;
    state.student.preferred_levels = [...state.constraints.levels];
    state.student.persona_preset = state.activeAhpPreset;
  }

  async function saveCurrentProfileAndRun() {
    if (state.savingProfile) return;
    syncFormInputsIntoState();
    const trimmedName = String(state.student.full_name || "").trim();
    if (!trimmedName) {
      alert("Vui lòng nhập Họ và tên sinh viên trước khi lưu hồ sơ.");
      const nameEl = document.getElementById("inp-student-name");
      if (nameEl) nameEl.focus();
      return;
    }

    const copyingSample = Number(state.student.is_sample) === 1;
    const original = state.snapshot.student_profiles.find((p) => p.id === state.student.id);
    const studentCode = String(state.student.student_code || "").trim();
    const payloadToSave = {
      student_code: copyingSample && studentCode === original?.student_code ? "" : studentCode,
      full_name: trimmedName,
      major_code: state.student.major_code,
      gpa: Number(state.student.gpa),
      english_tier: Number(state.student.english_tier),
      english_cert: state.student.english_cert || "",
      internship_months: Number(state.student.internship_months),
      province_code: state.student.province_code,
      ward_code: state.student.ward_code,
      street_address: state.student.street_address || "",
      min_expected_salary: Number(state.constraints.min_expected_salary),
      max_radius_km: Number(state.constraints.max_radius_km),
      preferred_work_mode: state.constraints.preferred_work_mode,
      preferred_levels: state.constraints.levels,
      career_goal: state.student.career_goal || "",
      persona_preset: state.activeAhpPreset,
      skill_ids: state.student.skill_ids || [],
    };

    state.savingProfile = true;
    renderApp();
    try {
      if (state.apiConnected) {
        const isUpdatingUserDbProfile =
          !state.isCreatingNew &&
          Number(state.student.is_sample) === 0 &&
          state.student.id;
        const url = isUpdatingUserDbProfile
          ? `${API_BASE}/students/${state.student.id}`
          : `${API_BASE}/students`;
        const method = isUpdatingUserDbProfile ? "PUT" : "POST";

        const resp = await fetch(url, {
          method,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payloadToSave),
        });
        const data = await resp.json();
        if (!resp.ok) {
          throw new Error(data.error || "Không thể lưu hồ sơ vào SQLite.");
        }
        const savedStu = data.student;
        state.snapshot.student_profiles = [
          savedStu,
          ...state.snapshot.student_profiles.filter((p) => p.id !== savedStu.id),
        ];
        state.student = { ...savedStu, _source: "db" };
        state.selectedProfileKey = `db:${savedStu.id}`;
        state.saveStatusMessage = `Đã lưu hồ sơ ${savedStu.full_name} vào SQLite.`;
      } else {
        const localId = state.student.local_id || `LP_${Date.now()}`;
        const record = { ...payloadToSave, local_id: localId, is_sample: 0, _source: "local" };
        const previousProfiles = state.localCustomProfiles;
        state.localCustomProfiles = [record, ...previousProfiles.filter((p) => p.local_id !== localId)];
        try {
          saveLocalProfiles();
        } catch {
          state.localCustomProfiles = previousProfiles;
          throw new Error("Trình duyệt không cho phép lưu hồ sơ.");
        }
        state.student = clone(record);
        state.selectedProfileKey = `local:${localId}`;
        state.saveStatusMessage = `Đã lưu hồ sơ ${record.full_name} trong trình duyệt.`;
      }
      state.isCreatingNew = false;
      recomputeDSS();
      if (state.apiConnected && state.dssResult.ahp.is_consistent) {
        const { ahp_matrix, ahp_preset, constraints } = decisionPayload();
        try {
          const session = await fetch(`${API_BASE}/dss/recommend`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ student_id: state.student.id, ahp_matrix, ahp_preset, constraints }),
          });
          if (!session.ok) throw new Error();
        } catch {
          state.saveStatusMessage += " Phiên phân tích chưa được ghi vào lịch sử.";
        }
      }
    } catch (error) {
      alert(error.message);
    } finally {
      state.savingProfile = false;
      renderApp();
    }
  }

  function decisionPayload() {
    return {
      student: {
        ...state.student,
        full_name: String(state.student.full_name || "").trim() || "Sinh viên mới",
      },
      ahp_matrix: state.ahpMatrix,
      ahp_preset: state.activeAhpPreset,
      constraints: state.constraints,
    };
  }

  function recomputeDSS() {
    // The recommendation API writes a history record. Form edits and previews
    // use the bundled engine, with the live catalog when the server is connected.
    state.dssResult = window.DSSClientEngine.runPipelineLocal(state.snapshot, decisionPayload(), true);

    const ranked = state.dssResult.ranked_jobs;
    if (!ranked.some((job) => job.id === state.selectedJobId)) {
      state.selectedJobId = ranked[0]?.id ?? null;
    }
    recomputeWhatIf();
  }

  function refreshDSS() {
    recomputeDSS();
    renderApp();
  }

  function recomputeWhatIf() {
    const selected = new Set(state.student.skill_ids.map(Number));
    const roadmapIds = new Set(state.dssResult.skill_gap_roadmap.map((skill) => Number(skill.skill_id)));
    state.whatIfAddedSkillIds = new Set([...state.whatIfAddedSkillIds].filter(
      (id) => roadmapIds.has(id) && !selected.has(id)
    ));
    state.whatIfResult = window.DSSClientEngine.runWhatIfLocal(state.snapshot, {
      ...decisionPayload(),
      added_skill_ids: Array.from(state.whatIfAddedSkillIds),
      simulated_english_tier: state.whatIfEnglishTier ?? state.student.english_tier,
      simulated_internship_months: state.whatIfInternMonths ?? state.student.internship_months,
    });
  }

  // =========================================================================
  // SVG WIDGET VISUALS (iOS Activity Rings, C* Ring, CR Gauge, 4-Color Radar)
  // =========================================================================
  function buildActivityRingsSVG(skillRatio, jobRatio, gpaRatio) {
    const rings = [
      { r: 58, ratio: Math.min(1, Math.max(0, skillRatio)), color: "var(--c1-color)" },
      { r: 44, ratio: Math.min(1, Math.max(0, jobRatio)), color: "var(--c2-color)" },
      { r: 30, ratio: Math.min(1, Math.max(0, gpaRatio)), color: "var(--c4-color)" },
    ];
    const trackStroke = state.theme === "dark" ? "rgba(255,255,255,0.1)" : "rgba(15,23,42,0.07)";

    return `
      <svg width="144" height="144" viewBox="0 0 144 144" aria-hidden="true">
        <g transform="rotate(-90 72 72)">
          ${rings
            .map((rg) => {
              const circ = 2 * Math.PI * rg.r;
              const offset = circ * (1 - rg.ratio);
              return `
                <circle cx="72" cy="72" r="${rg.r}" fill="none" stroke="${trackStroke}" stroke-width="10" />
                ${rg.ratio > 0 ? `<circle cx="72" cy="72" r="${rg.r}" fill="none" stroke="${rg.color}" stroke-width="10"
                  stroke-linecap="round" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}" />` : ""}
              `;
            })
            .join("")}
        </g>
      </svg>
    `;
  }

  function buildMiniScoreRingSVG(cStar) {
    const pct = Math.round(Number(cStar) * 100);
    const r = 21;
    const circ = 2 * Math.PI * r;
    const offset = circ * (1 - Math.min(1, Math.max(0, Number(cStar))));
    const color = pct >= 75 ? "#34C759" : pct >= 50 ? "#007AFF" : "#FF9500";
    const track = state.theme === "dark" ? "rgba(255,255,255,0.12)" : "rgba(15,23,42,0.08)";

    return `
      <div class="job-cstar-ring-wrap" title="Độ gần lý tưởng C* = ${Number(cStar).toFixed(4)}">
        <svg width="54" height="54" viewBox="0 0 54 54">
          <circle cx="27" cy="27" r="${r}" fill="none" stroke="${track}" stroke-width="5" />
          <circle cx="27" cy="27" r="${r}" fill="none" stroke="${color}" stroke-width="5"
            stroke-linecap="round" transform="rotate(-90 27 27)"
            stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}" />
          <text x="27" y="28" text-anchor="middle" dominant-baseline="middle"
            font-size="11.5" font-weight="800" fill="currentColor">${pct}%</text>
        </svg>
        <span style="font-size:10.5px; color:var(--ios-text-muted); font-weight:700;">C* ${Number(cStar).toFixed(3)}</span>
      </div>
    `;
  }

  function buildCRGaugeSVG(cr, isConsistent) {
    const clampedPct = Math.min(100, Math.max(0, (cr / 0.2) * 100)); // 0.10 nằm ngay chính giữa vòng cung (50%)
    const r = 56;
    const halfCirc = Math.PI * r;
    const offset = halfCirc * (1 - clampedPct / 100);
    const color = isConsistent ? "#10B981" : "#FF3B30";
    const track = state.theme === "dark" ? "rgba(255,255,255,0.12)" : "rgba(15,23,42,0.08)";

    return `
      <div style="display:flex; flex-direction:column; align-items:center; margin:4px 0 10px;">
        <svg width="160" height="96" viewBox="0 0 160 96">
          <path d="M 24 82 A 56 56 0 0 1 136 82" fill="none" stroke="${track}" stroke-width="12" stroke-linecap="round" />
          <path d="M 24 82 A 56 56 0 0 1 136 82" fill="none" stroke="${color}" stroke-width="12" stroke-linecap="round"
            stroke-dasharray="${halfCirc.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}" />
          <text x="80" y="64" text-anchor="middle" font-size="20" font-weight="800" fill="${color}">
            ${(cr * 100).toFixed(1)}%
          </text>
          <text x="80" y="83" text-anchor="middle" font-size="11" font-weight="600" fill="var(--ios-text-muted)">
            Ngưỡng CR &lt; 10%
          </text>
        </svg>
      </div>
    `;
  }

  function buildRadar4ChartSVG(selectedJob, top1Job) {
    if (!selectedJob) return "";
    const width = 340;
    const height = 250;
    const cx = width / 2;
    const cy = height / 2 + 2;
    const radius = 84;
    const axesMeta = [
      { label: "C1 Kỹ năng", color: "#007AFF" },
      { label: "C2 Lương", color: "#34C759" },
      { label: "C3 Đi lại", color: "#FF9500" },
      { label: "C4 Hồ sơ", color: "#5856D6" },
    ];

    function norm4(job) {
      const cv = job.evaluation.criteria_values;
      const c3Comfort = Math.max(0.1, Math.min(1.0, 1.0 - (cv.C3 / 50.0) * 0.9));
      return [
        Math.max(0.08, Math.min(1.0, cv.C1 / 100.0)),
        Math.max(0.08, Math.min(1.0, cv.C2 / 26.0)),
        c3Comfort,
        Math.max(0.08, Math.min(1.0, cv.C4 / 10.0)),
      ];
    }

    const selVals = norm4(selectedJob);
    const topVals = top1Job ? norm4(top1Job) : selVals;
    const strokeGrid = state.theme === "dark" ? "rgba(255,255,255,0.14)" : "#CBD5E1";

    function getPt(idx, ratio) {
      const angle = (Math.PI * 2 * idx) / 4 - Math.PI / 2;
      const x = cx + radius * ratio * Math.cos(angle);
      const y = cy + radius * ratio * Math.sin(angle);
      return [x, y];
    }

    let grids = "";
    [0.33, 0.66, 1.0].forEach((lv) => {
      const pts = [0, 1, 2, 3]
        .map((i) => getPt(i, lv).map((n) => n.toFixed(1)).join(","))
        .join(" ");
      grids += `<polygon points="${pts}" fill="none" stroke="${strokeGrid}" stroke-width="1" stroke-dasharray="${
        lv === 1.0 ? "none" : "3,3"
      }" />`;
    });

    let axes = "";
    let lbls = "";
    const anchors = ["middle", "start", "middle", "end"];
    const offsets = [
      [0, -13],
      [10, 0],
      [0, 15],
      [-10, 0],
    ];
    for (let i = 0; i < 4; i++) {
      const [ex, ey] = getPt(i, 1.0);
      axes += `<line x1="${cx}" y1="${cy}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="${strokeGrid}" stroke-width="1" />`;
      const [lx, ly] = getPt(i, 1.08);
      lbls += `<text x="${(lx + offsets[i][0]).toFixed(1)}" y="${(ly + offsets[i][1]).toFixed(
        1
      )}" text-anchor="${anchors[i]}" dominant-baseline="middle" font-size="11.5" font-weight="800" fill="${
        axesMeta[i].color
      }">${axesMeta[i].label}</text>`;
    }

    const topPoly = [0, 1, 2, 3]
      .map((i) => getPt(i, topVals[i]).map((n) => n.toFixed(1)).join(","))
      .join(" ");
    const selPts = [0, 1, 2, 3].map((i) => getPt(i, selVals[i]));
    const selPoly = selPts.map((p) => p.map((n) => n.toFixed(1)).join(",")).join(" ");
    const dots = selPts
      .map(
        (p, i) =>
          `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="4.5" fill="${axesMeta[i].color}" stroke="#fff" stroke-width="1.5" />`
      )
      .join("");

    return `
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="240">
        ${grids}
        ${axes}
        <polygon points="${topPoly}" fill="rgba(16, 185, 129, 0.12)" stroke="#10B981" stroke-width="1.8" stroke-dasharray="4,3" />
        <polygon points="${selPoly}" fill="rgba(0, 122, 255, 0.20)" stroke="#007AFF" stroke-width="2.5" />
        ${dots}
        ${lbls}
      </svg>
      <div style="display:flex; justify-content:center; gap:16px; font-size:11.5px; color:var(--ios-text-sec);">
        <span><strong style="color:#007AFF;">●</strong> Đang xem (#${selectedJob.topsis.rank})</span>
        <span><strong style="color:#10B981;">◌</strong> Dẫn đầu (#1 ${top1Job ? escapeHtml(top1Job.company_short) : ""})</span>
      </div>
    `;
  }

  // =========================================================================
  // TRANG 1: TỔNG QUAN BENTO (OVERVIEW)
  // =========================================================================
  function renderOverviewPage() {
    const res = state.dssResult;
    const stu = res.student;
    const fr = res.filter_report;
    const ahp = res.ahp;
    const top3 = ahp.is_consistent ? res.ranked_jobs.slice(0, 3) : [];
    const skillCount = (stu.skill_ids || []).length;

    return `
      <div class="stage-top-bar">
        <div>
          <div class="stage-eyebrow">Không gian Trợ giúp Quyết định</div>
          <h2 class="stage-title">Tổng quan Hồ sơ & Gợi ý</h2>
          <p class="stage-subtitle">Tóm tắt năng lực hiện tại, trọng số ưu tiên 4 tiêu chí và các vị trí phù hợp nhất dành cho bạn.</p>
        </div>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
          <button type="button" class="ios-btn ios-btn-secondary btn-goto-page" data-page="profile">
            ✏️ Chỉnh sửa hồ sơ
          </button>
          <button type="button" class="ios-btn ios-btn-primary btn-goto-page" data-page="jobs">
            Xem tất cả ${fr.eligible_count} việc làm →
          </button>
        </div>
      </div>

      <div class="bento-grid">
        <!-- Widget 1: Thẻ Định danh Sinh viên -->
        <div class="bento-widget col-7">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c1">👤</span>
                Thẻ Hồ sơ Sinh viên Tốt nghiệp
              </div>
              <div class="widget-desc">Thông tin học vấn và vị trí cư trú theo địa giới hành chính 2025</div>
            </div>
            <span class="ios-pill ${Number(stu.is_sample) === 1 ? "pill-neutral" : "pill-success"}">
              ${Number(stu.is_sample) === 1 ? "Hồ sơ mẫu" : "Hồ sơ của bạn"}
            </span>
          </div>

          <div style="display:flex; align-items:center; gap:16px; padding:14px 16px; background:var(--ios-inset); border-radius:18px; margin-bottom:14px;">
            <div class="sb-avatar" style="width:54px; height:54px; font-size:18px;">
              ${escapeHtml(getInitials(stu.full_name))}
            </div>
            <div style="min-width:0; flex:1;">
              <div style="font-size:17px; font-weight:800;">${escapeHtml(stu.full_name)}</div>
              <div style="font-size:13px; color:var(--ios-text-sec); margin-top:2px;">
                <strong>[${escapeHtml(stu.major_code)}]</strong> ${escapeHtml(stu.major_name)}
              </div>
              <div style="font-size:12.5px; color:var(--ios-text-muted); margin-top:3px;">
                📍 ${escapeHtml(stu.full_address)}
              </div>
            </div>
          </div>

          <div class="crit-bento-pills">
            <div class="crit-pill-box tone-c4">
              <div class="cp-label">Điểm GPA</div>
              <div class="cp-val">${Number(stu.gpa).toFixed(2)} / 4.0</div>
            </div>
            <div class="crit-pill-box tone-c1">
              <div class="cp-label">Ngoại ngữ</div>
              <div class="cp-val">Bậc ${stu.english_tier}/6</div>
            </div>
            <div class="crit-pill-box tone-c2">
              <div class="cp-label">Kinh nghiệm</div>
              <div class="cp-val">${stu.internship_months} tháng</div>
            </div>
            <div class="crit-pill-box tone-c3">
              <div class="cp-label">Bán kính chọn</div>
              <div class="cp-val">≤ ${fr.max_radius_km} km</div>
            </div>
          </div>
        </div>

        <!-- Widget 2: Vòng tròn Chỉ số iOS Activity Rings -->
        <div class="bento-widget col-5">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c2">◎</span>
                Chỉ số Đáp ứng Hiện tại
              </div>
              <div class="widget-desc">Tương quan kỹ năng, cơ hội phù hợp và học lực</div>
            </div>
          </div>

          <div style="display:flex; align-items:center; justify-content:space-around; gap:16px; flex-wrap:wrap;">
            ${buildActivityRingsSVG(
              skillCount / Math.max(1, state.snapshot.skills.length),
              fr.eligible_count / Math.max(1, fr.total_jobs),
              Number(stu.gpa) / 4.0
            )}
            <div style="display:flex; flex-direction:column; gap:10px; flex:1; min-width:165px;">
              <div>
                <div style="font-size:11.5px; color:var(--ios-text-muted); font-weight:700;">
                  <span class="dot-c" style="background:#007AFF;"></span>KỸ NĂNG ĐÃ TÍCH
                </div>
                <div style="font-size:18px; font-weight:800;">${skillCount} <span style="font-size:12.5px; font-weight:600; color:var(--ios-text-muted);">/ ${state.snapshot.skills.length} kỹ năng</span></div>
              </div>
              <div>
                <div style="font-size:11.5px; color:var(--ios-text-muted); font-weight:700;">
                  <span class="dot-c" style="background:#34C759;"></span>${fr.allow_soft_mismatch ? "TIN ĐANG XÉT" : "VIỆC ĐỦ ĐIỀU KIỆN"}
                </div>
                <div style="font-size:18px; font-weight:800;">${fr.eligible_count} <span style="font-size:12.5px; font-weight:600; color:var(--ios-text-muted);">/ ${fr.total_jobs} tin</span></div>
              </div>
              <div>
                <div style="font-size:11.5px; color:var(--ios-text-muted); font-weight:700;">
                  <span class="dot-c" style="background:#5856D6;"></span>GPA
                </div>
                <div style="font-size:18px; font-weight:800; color:var(--ios-success);">
                  ${Number(stu.gpa).toFixed(2)} <span style="font-size:12.5px; font-weight:600; color:var(--ios-text-muted);">/ 4,00</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Widget 3: Trọng số 4 Tiêu chí -->
        <div class="bento-widget col-5">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c4">⚖️</span>
                Trọng số AHP 4 Tiêu chí
              </div>
              <div class="widget-desc">Độ nhất quán CR = ${(ahp.cr * 100).toFixed(1)}% (${ahp.is_consistent ? "Hợp lệ" : "Cần chỉnh"})</div>
            </div>
            <button type="button" class="ios-btn ios-btn-tinted ios-btn-sm btn-goto-page" data-page="ahp">
              Cân chỉnh
            </button>
          </div>

          <div class="weight-segmented-bar">
            <div class="w-seg-c1" style="width:${(ahp.weights[0] * 100).toFixed(1)}%;"></div>
            <div class="w-seg-c2" style="width:${(ahp.weights[1] * 100).toFixed(1)}%;"></div>
            <div class="w-seg-c3" style="width:${(ahp.weights[2] * 100).toFixed(1)}%;"></div>
            <div class="w-seg-c4" style="width:${(ahp.weights[3] * 100).toFixed(1)}%;"></div>
          </div>

          <div class="weight-legend-grid">
            ${res.criteria
              .map((c, idx) => {
                const m = CRIT_META[c.code];
                return `
                <div class="weight-legend-item">
                  <span><span class="dot-c" style="background:${m.dot};"></span>${c.code} ${escapeHtml(c.short_name)}</span>
                  <strong>${(ahp.weights[idx] * 100).toFixed(0)}%</strong>
                </div>
              `;
              })
              .join("")}
          </div>
        </div>

        <!-- Widget 4: Spotlight Top 3 Việc làm -->
        <div class="bento-widget col-7">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c3">🏆</span>
                Top 3 Việc làm Phù hợp Nhất Hiện tại
              </div>
              <div class="widget-desc">Chạm vào một công việc để mở trang phân tích đa chiều chi tiết</div>
            </div>
            <button type="button" class="ios-btn ios-btn-tinted ios-btn-sm btn-goto-page" data-page="jobs">
              Tất cả (${fr.eligible_count})
            </button>
          </div>

          ${
            !ahp.is_consistent ? renderAhpWarning()
              : top3.length === 0
              ? `
              <div style="padding:22px; background:var(--ios-inset); border-radius:16px; text-align:center; color:var(--ios-text-sec);">
                Hiện có <strong>0 việc làm</strong> thỏa mãn đồng thời mọi điều kiện lọc. Hãy tích thêm kỹ năng hoặc thử phòng Lab What-If!
              </div>
            `
              : `
              <div style="display:flex; flex-direction:column; gap:10px;">
                ${top3
                  .map((job) => {
                    const cv = job.evaluation.criteria_values;
                    const dist = job.evaluation.distance_info;
                    return `
                    <div class="ios-field btn-spotlight-job" data-job-id="${job.id}" role="button" tabindex="0" aria-label="Xem chi tiết ${escapeHtml(job.title)}"
                      style="flex-direction:row; align-items:center; justify-content:space-between; gap:12px; cursor:pointer; padding:12px 15px;">
                      <div style="display:flex; align-items:center; gap:12px; min-width:0;">
                        <div class="job-rank-badge top-${job.topsis.rank}">#${job.topsis.rank}</div>
                        <div style="min-width:0;">
                          <div style="font-weight:700; font-size:14px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
                            ${escapeHtml(job.title)}
                          </div>
                          <div style="font-size:12px; color:var(--ios-text-sec); margin-top:2px;">
                            <strong>${escapeHtml(job.company_short)}</strong> • ${escapeHtml(job.office_name)} (${job.work_mode})
                            • 📍 ${dist.office_distance_km_display} km <span class="est-badge">Ước tính</span>
                          </div>
                        </div>
                      </div>
                      <div style="text-align:right; flex-shrink:0;">
                        <div style="font-weight:800; font-size:15px; color:var(--c1-color);">C* ${job.topsis.c_star.toFixed(3)}</div>
                        <div style="font-size:11.5px; color:var(--c2-text); font-weight:700;">TB ${cv.C2} tr/tháng</div>
                      </div>
                    </div>
                  `;
                  })
                  .join("")}
              </div>
            `
          }
        </div>
      </div>
    `;
  }

  // =========================================================================
  // TRANG 2: HỒ SƠ, ĐỊA CHỈ 2025 & KỸ NĂNG (PROFILE STUDIO)
  // =========================================================================
  function normalizeSearch(text) {
    return String(text || "").normalize("NFD").replace(/\p{M}/gu, "")
      .toLowerCase().replace(/đ/g, "d").replace(/[^\p{L}\p{N}]+/gu, " ").trim();
  }

  function findLegacyMatches(queryText) {
    const q = normalizeSearch(queryText);
    if (!q) return [];
    const aliases = state.snapshot.legacy_address_aliases || [];
    const byKeyword = aliases.filter((a) => normalizeSearch(a.legacy_keyword).includes(q));
    const byDetails = aliases.filter(
      (a) => normalizeSearch(a.hint_note).includes(q) || normalizeSearch(a.ward_name).includes(q)
    );
    const matches = new Map();
    for (const alias of [...byKeyword, ...byDetails]) {
      if (!matches.has(alias.ward_code)) matches.set(alias.ward_code, alias);
    }
    if (matches.size) return [...matches.values()].slice(0, 6);

    return state.snapshot.wards
      .filter(
        (w) => normalizeSearch(w.name).includes(q) || normalizeSearch(w.area_note).includes(q)
      )
      .slice(0, 6)
      .map((w) => {
        const p = state.snapshot.provinces.find((pr) => pr.code === w.province_code);
        return {
          legacy_keyword: w.name,
          province_code: w.province_code,
          province_name: p ? p.name : w.province_code,
          ward_code: w.code,
          ward_name: w.name,
          hint_note: w.area_note || "",
        };
      });
  }

  function renderProfilePage() {
    const s = state.student;
    const c = state.constraints;
    const provinces = state.snapshot.provinces;
    const wardsInProvince = state.snapshot.wards.filter(
      (w) => w.province_code === s.province_code
    );
    const currentWard =
      wardsInProvince.find((w) => w.code === s.ward_code) || wardsInProvince[0];
    const majors = state.snapshot.majors;
    const skills = state.snapshot.skills;
    const stuSkillSet = new Set((s.skill_ids || []).map((x) => Number(x)));
    const legacyCandidates = findLegacyMatches(state.legacyQuery);

    const categories = [
      { key: "ALL", label: `Tất cả (${skills.length})` },
      { key: "Programming", label: "Lập trình" },
      { key: "Web_Mobile", label: "Web & Mobile" },
      { key: "Data_AI", label: "Dữ liệu & AI" },
      { key: "System_DevOps", label: "Cloud & DevOps" },
      { key: "Embedded_Hardware", label: "Nhúng & TĐH" },
      { key: "Business_Domain", label: "BA & ERP" },
      { key: "SoftSkill", label: "Kỹ năng mềm" },
      { key: "Language", label: "Ngoại ngữ" },
    ];

    const skillQuery = normalizeSearch(state.skillSearchText);
    const filteredSkills = skills.filter((sk) => {
      if (state.activeSkillCategory !== "ALL" && sk.category !== state.activeSkillCategory) {
        return false;
      }
      return normalizeSearch(sk.name).includes(skillQuery);
    });

    return `
      ${state.saveStatusMessage ? `<div class="ios-toast" role="status"><span>✓ ${escapeHtml(state.saveStatusMessage)}</span></div>` : ""}

      <div class="stage-top-bar">
        <div>
          <div class="stage-eyebrow">Thiết lập Cá nhân hóa</div>
          <h2 class="stage-title">${state.isCreatingNew ? "Tạo Hồ sơ Sinh viên Mới" : "Hồ sơ, Địa chỉ & Kỹ năng"}</h2>
          <p class="stage-subtitle">Mọi thay đổi được tự động tính toán trực tiếp trên mô hình 4 tiêu chí.</p>
        </div>
      </div>

      <div class="bento-grid">
        <!-- Widget 1: Học vấn HUST -->
        <div class="bento-widget col-6">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c4">🎓</span>
                Thông tin Cá nhân & Học vấn HUST
              </div>
              <div class="widget-desc">Đầu vào cho tiêu chí C4 (Hồ sơ: 0,20×NN + 0,25×KN + 0,15×GPA + 0,40×Ngành)</div>
            </div>
          </div>

          <div class="ios-form-grid">
            <div class="ios-field">
              <label for="inp-student-name">HỌ VÀ TÊN SINH VIÊN</label>
              <input id="inp-student-name" class="ios-input" autocomplete="name" required placeholder="Nhập họ và tên..." value="${escapeHtml(s.full_name)}" />
            </div>

            <div class="ios-field">
              <label for="inp-student-code">MÃ SỐ SINH VIÊN (TÙY CHỌN)</label>
              <input id="inp-student-code" class="ios-input" placeholder="VD: 20215099" value="${escapeHtml(s.student_code || "")}" />
            </div>

            <div class="ios-field full">
              <label for="sel-major">CHƯƠNG TRÌNH ĐÀO TẠO (ĐHBK HÀ NỘI)</label>
              <select id="sel-major" class="ios-select">
                ${majors
                  .map((m) => {
                    const tag =
                      m.domain_group === "IT_HUST"
                        ? "CNTT HUST • 10đ việc IT"
                        : m.domain_group === "AUTOMATION"
                        ? "TĐH / ĐTVT • 10đ TĐH, 8đ IT"
                        : "Ngành khác • 4đ trái ngành";
                    return `<option value="${m.code}" ${m.code === s.major_code ? "selected" : ""}>[${m.code}] ${escapeHtml(m.name)} (${tag})</option>`;
                  })
                  .join("")}
              </select>
            </div>

            <div class="ios-field">
              <label for="inp-gpa">ĐIỂM TÍCH LŨY GPA (THANG 4)</label>
              <input id="inp-gpa" type="number" min="0" max="4" step="0.01" value="${s.gpa}" class="ios-input" />
            </div>

            <div class="ios-field">
              <label for="inp-exp">KINH NGHIỆM THỰC TẬP (THÁNG)</label>
              <input id="inp-exp" type="number" min="0" max="48" step="1" value="${s.internship_months}" class="ios-input" />
            </div>

            <div class="ios-field">
              <label for="sel-english">TRÌNH ĐỘ NGOẠI NGỮ</label>
              <select id="sel-english" class="ios-select">
                ${ENGLISH_TIERS.map(
                  (e) => `<option value="${e.tier}" ${Number(s.english_tier) === e.tier ? "selected" : ""}>${e.label}</option>`
                ).join("")}
              </select>
            </div>

            <div class="ios-field">
              <label for="inp-eng-cert">CHỨNG CHỈ (TÙY CHỌN)</label>
              <input id="inp-eng-cert" class="ios-input" placeholder="VD: IELTS 7.0 / TOEIC 750" value="${escapeHtml(s.english_cert || "")}" />
            </div>

            <div class="ios-field full">
              <label for="inp-goal">ĐỊNH HƯỚNG NGHỀ NGHIỆP</label>
              <input id="inp-goal" class="ios-input" placeholder="VD: Kỹ sư Backend / AI tại Hà Nội" value="${escapeHtml(s.career_goal || "")}" />
            </div>
          </div>
        </div>

        <!-- Widget 2: Địa chỉ Hành chính 2025 & Tra cứu Địa danh Cũ -->
        <div class="bento-widget col-6">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c3">📍</span>
                Địa chỉ Hành chính 2025 & Định vị Khoảng cách
              </div>
              <div class="widget-desc">Dùng phường/xã bạn chọn để ước tính khoảng cách một chiều đến văn phòng.</div>
            </div>
          </div>

          <div class="spotlight-box" style="margin-bottom:12px;">
            <div style="font-size:12px; font-weight:700; color:var(--c1-text);">
              🔍 Chuyển đổi nhanh từ Quận/Huyện hoặc Phường cũ sang Địa chỉ mới:
            </div>
            <div class="spotlight-input-wrap">
              <span>🔎</span>
              <input
                id="inp-legacy-search"
                class="ios-input"
                style="font-size:13px;"
                placeholder="Gõ tên cũ: Ngã Tư Sở, Bách Khoa, Cầu Giấy, Quận 1, Thủ Đức..."
                aria-label="Tìm địa danh cũ"
                value="${escapeHtml(state.legacyQuery)}"
              />
            </div>
            <div class="legacy-quick-chips">
              ${["Ngã Tư Sở", "Bách Khoa", "Quận Cầu Giấy", "Hòa Lạc", "Quận 1", "TP. Thủ Đức"]
                .map((kw) => `<button type="button" class="legacy-q-chip" data-kw="${kw}">${kw}</button>`)
                .join("")}
            </div>

            ${
              legacyCandidates.length > 0
                ? `
              <div style="margin-top:8px;">
                ${legacyCandidates
                  .map(
                    (cand) => `
                  <div class="legacy-match-card">
                    <div>
                      <div style="font-weight:700; font-size:13px;">${escapeHtml(cand.ward_name)} — ${escapeHtml(cand.province_name)}</div>
                      <div style="font-size:11.5px; color:var(--ios-text-sec);">${escapeHtml(cand.hint_note)}</div>
                    </div>
                    <button type="button" class="ios-btn ios-btn-primary ios-btn-sm btn-pick-legacy"
                      data-prov="${cand.province_code}" data-ward="${cand.ward_code}">
                      Xác nhận
                    </button>
                  </div>
                `
                  )
                  .join("")}
              </div>
            `
                : state.legacyQuery.trim() ? '<p class="widget-desc" role="status">Chưa tìm thấy địa danh trong danh mục. Hãy chọn tỉnh/thành và phường/xã bên dưới.</p>' : ""
            }
          </div>

          <div class="ios-form-grid">
            <div class="ios-field">
              <label for="sel-province">TỈNH / THÀNH PHỐ</label>
              <select id="sel-province" class="ios-select">
                ${provinces
                  .map(
                    (p) => `<option value="${p.code}" ${p.code === s.province_code ? "selected" : ""}>${escapeHtml(p.name)}</option>`
                  )
                  .join("")}
              </select>
            </div>

            <div class="ios-field">
              <label for="sel-ward">XÃ / PHƯỜNG / ĐẶC KHU</label>
              <select id="sel-ward" class="ios-select">
                ${wardsInProvince
                  .map(
                    (w) => `<option value="${w.code}" ${w.code === (currentWard && currentWard.code) ? "selected" : ""}>${escapeHtml(w.name)}</option>`
                  )
                  .join("")}
              </select>
            </div>

            <div class="ios-field full">
              <label for="inp-street">SỐ NHÀ, TÊN ĐƯỜNG, NGÕ HOẶC THÔN</label>
              <input id="inp-street" class="ios-input" placeholder="VD: Số 319 Tây Sơn" value="${escapeHtml(s.street_address || "")}" />
            </div>

            ${
              currentWard && currentWard.area_note
                ? `
              <div class="ios-field full" style="background:var(--c3-bg); border-color:var(--c3-border);">
                <div style="font-size:12px; color:var(--c3-text); font-weight:600;">
                  📌 Khu vực tham chiếu của <strong>${escapeHtml(currentWard.name)}</strong>: ${escapeHtml(currentWard.area_note)}
                </div>
              </div>
            `
                : ""
            }
          </div>
        </div>

        <!-- Widget 3: Mong muốn & Điều kiện Lọc (iOS Controls) -->
        <div class="bento-widget col-12">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c2">🎛️</span>
                Mong muốn Việc làm & Bộ lọc Điều kiện Tuyển dụng
              </div>
              <div class="widget-desc">Onsite/Hybrid xét trong bán kính ≤ 50 km; văn phòng xa hơn 50 km tự động chỉ xét tin Remote</div>
            </div>
          </div>

          <div class="bento-grid" style="gap:14px;">
            <div class="col-4">
              <div class="ios-field">
                <label for="inp-min-sal"><span>LƯƠNG KỲ VỌNG TỐI THIỂU</span> <strong id="min-sal-value" style="color:var(--c2-text);">${c.min_expected_salary} triệu/tháng</strong></label>
                <input id="inp-min-sal" type="range" min="0" max="${Math.max(30, c.min_expected_salary)}" step="0.5" value="${c.min_expected_salary}" class="ios-range" />
              </div>
            </div>

            <div class="col-4">
              <div class="ios-field">
                <label for="inp-max-rad"><span>BÁN KÍNH ĐI LẠI TỐI ĐA</span> <strong id="max-rad-value" style="color:var(--c3-text);">${c.max_radius_km} km (≤ 50 km)</strong></label>
                <input id="inp-max-rad" type="range" min="${Math.min(5, c.max_radius_km)}" max="50" step="0.5" value="${c.max_radius_km}" class="ios-range" />
              </div>
            </div>

            <div class="col-4">
              <div style="font-size:11.5px; font-weight:700; color:var(--ios-text-muted); margin-bottom:5px;">HÌNH THỨC LÀM VIỆC</div>
              <div class="ios-segmented">
                ${[
                  { v: "Any", l: "Tất cả" },
                  { v: "Onsite", l: "Onsite" },
                  { v: "Hybrid", l: "Hybrid" },
                  { v: "Remote", l: "Remote" },
                ]
                  .map(
                    (m) => `
                  <button type="button" class="seg-item btn-seg-mode ${c.preferred_work_mode === m.v ? "active" : ""}" data-mode="${m.v}" aria-pressed="${c.preferred_work_mode === m.v}">
                    ${m.l}
                  </button>
                `
                  )
                  .join("")}
              </div>
            </div>

            <div class="col-6">
              <div class="ios-field" style="flex-direction:row; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:8px;">
                <span style="font-size:12px; font-weight:700; color:var(--ios-text-muted);">CẤP ĐỘ VỊ TRÍ:</span>
                <div style="display:flex; gap:6px; flex-wrap:wrap;">
                  ${ALL_LEVELS.map((lv) => {
                    const active = c.levels.includes(lv);
                    return `
                      <button type="button" class="legacy-q-chip btn-toggle-level" data-lv="${lv}"
                        aria-pressed="${active}"
                        style="${active ? "background:var(--c1-bg); color:var(--c1-text); border-color:var(--c1-color);" : ""}">
                        ${active ? "✓ " : ""}${lv}
                      </button>
                    `;
                  }).join("")}
                </div>
              </div>
            </div>

            <div class="col-6">
              <div class="ios-switch-row">
                <div>
                  <div style="font-weight:700; font-size:13px;">Xem mở rộng cả tin chưa đủ điều kiện mềm</div>
                  <div style="font-size:11.5px; color:var(--ios-text-muted);">Giữ lại tin thiếu kỹ năng bắt buộc / GPA / NN / KN kèm cảnh báo</div>
                </div>
                <label class="ios-switch">
                  <input type="checkbox" id="chk-soft-mismatch" role="switch" aria-label="Xem cả tin chưa đủ điều kiện mềm" ${c.allow_soft_mismatch ? "checked" : ""} />
                  <span class="ios-switch-slider"></span>
                </label>
              </div>
            </div>
          </div>
        </div>

        <!-- Widget 4: Pill Chips Kỹ năng Có / Không -->
        <div class="bento-widget col-12">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c1">⚡</span>
                Kỹ năng Hiện có — Chạm để Tích Có / Không
                <span class="ios-pill tone-c1">Đã chọn ${stuSkillSet.size} / ${skills.length}</span>
              </div>
              <div class="widget-desc">Chạm một lần để bật/tắt kỹ năng. Điểm C1 tính theo tổng trọng số kỹ năng yêu cầu của từng tin tuyển dụng.</div>
            </div>
            <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
              <div class="ios-field" style="padding:6px 12px; border-radius:999px;">
                <input id="inp-skill-search" class="ios-input" aria-label="Tìm kỹ năng" style="font-size:12.5px; width:190px;"
                  placeholder="🔎 Tìm nhanh (Python, PLC...)" value="${escapeHtml(state.skillSearchText)}" />
              </div>
              <button type="button" id="btn-clear-skills" class="ios-btn ios-btn-secondary ios-btn-sm">Bỏ chọn hết</button>
            </div>
          </div>

          <div class="ios-segmented" style="margin-bottom:14px;">
            ${categories
              .map(
                (cat) => `
              <button type="button" class="seg-item btn-skill-cat ${state.activeSkillCategory === cat.key ? "active" : ""}" data-cat="${cat.key}" aria-pressed="${state.activeSkillCategory === cat.key}">
                ${cat.label}
              </button>
            `
              )
              .join("")}
          </div>

          <div class="skill-pills-cloud">
            ${filteredSkills.length === 0 ? '<p class="widget-desc" role="status">Chưa tìm thấy kỹ năng phù hợp.</p>' : filteredSkills
              .map((sk) => {
                const selected = stuSkillSet.has(Number(sk.id));
                return `
                <button type="button" class="ios-skill-pill ${selected ? "selected" : ""}" data-skill-id="${sk.id}" aria-pressed="${selected}">
                  <span class="skill-check-circle" aria-hidden="true">${selected ? "✓" : ""}</span>
                  <span>${escapeHtml(sk.name)}</span>
                </button>
              `;
              })
              .join("")}
          </div>
        </div>
      </div>
      <div class="profile-actions">
        <button type="button" id="btn-save-profile" class="ios-btn ios-btn-success" ${state.savingProfile ? "disabled" : ""}>Lưu hồ sơ</button>
        <button type="button" id="btn-run-now" class="ios-btn ios-btn-primary">Xem kết quả gợi ý →</button>
      </div>
    `;
  }

  // =========================================================================
  // TRANG 3: CÂN CHỈNH ƯU TIÊN AHP 4×4 (PRIORITY MIXER)
  // =========================================================================
  function getPairRatios(value) {
    const ratios = [...AHP_RATIOS, 1, ...AHP_RATIOS.map((ratio) => 1 / ratio)];
    for (const current of [value, 1 / value]) {
      if (!ratios.some((ratio) => Math.abs(ratio - current) < 1e-8)) ratios.push(current);
    }
    return ratios.sort((a, b) => b - a);
  }

  function formatPairwiseSummary(val, leftName, rightName) {
    if (Math.abs(val - 1.0) < 1e-8) return "Hai tiêu chí quan trọng ngang nhau (1 : 1)";
    if (val > 1.0) {
      const disp = Math.abs(val - 4 / 3) < 0.03 ? "4/3" : Number(val.toFixed(2));
      return `Ưu tiên ${leftName} gấp ${disp} lần ${rightName}`;
    }
    const inv = 1.0 / val;
    const disp = Math.abs(inv - 4 / 3) < 0.03 ? "4/3" : Number(inv.toFixed(2));
    return `Ưu tiên ${rightName} gấp ${disp} lần ${leftName}`;
  }

  function renderAhpPage(ahp = state.dssResult.ahp) {
    const criteria = state.dssResult.criteria;
    const presets = Object.values(state.snapshot.ahp_presets);

    const pairs = [];
    for (let i = 0; i < 4; i++) {
      for (let j = i + 1; j < 4; j++) {
        pairs.push([i, j]);
      }
    }

    return `
      <div class="stage-top-bar">
        <div>
          <div class="stage-eyebrow">Phương pháp Phân tích Thứ bậc Saaty</div>
          <h2 class="stage-title">Cân chỉnh Trọng số Ưu tiên (AHP 4×4)</h2>
          <p class="stage-subtitle">Chọn cấu hình mẫu hoặc kéo thanh cân bằng trực quan giữa 6 cặp tiêu chí — đồng bộ tức thì với ma trận số.</p>
        </div>
        <button type="button" class="ios-btn ios-btn-primary btn-goto-page" data-page="jobs" data-ahp-apply ${ahp.is_consistent ? "" : "disabled"}>
          Áp dụng & Xem Xếp hạng →
        </button>
      </div>

      <div class="bento-grid">
        <!-- Widget 1: Persona Presets -->
        <div class="bento-widget col-12">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c4">✨</span>
                Cấu hình Ưu tiên Gợi ý (Chạm để nạp nhanh)
              </div>
              <div class="widget-desc">Mặc định hệ thống sử dụng tỷ lệ chuẩn 40% Kỹ năng • 30% Lương • 20% Khoảng cách • 10% Hồ sơ</div>
            </div>
          </div>

          <div class="persona-grid">
            ${presets
              .map((p) => {
                const pCalc = window.DSSClientEngine.calculateAHP(p.matrix);
                return `
                <button type="button" class="persona-bento-card ${state.activeAhpPreset === p.key ? "active" : ""}" data-preset="${p.key}" aria-pressed="${state.activeAhpPreset === p.key}" style="text-align:left;">
                  <span style="display:block; font-weight:700; font-size:13.5px;">${escapeHtml(p.name)}</span>
                  <span style="display:block; font-size:11.5px; color:var(--ios-text-sec); margin-top:4px; min-height:34px;">
                    ${escapeHtml(p.description)}
                  </span>
                  <span class="weight-segmented-bar" style="height:8px; margin:10px 0 4px;">
                    ${pCalc.weights.map((weight, index) => `<span class="w-seg-c${index + 1}" style="width:${(weight * 100).toFixed(2)}%"></span>`).join("")}
                  </span>
                  <span style="font-size:11px; font-weight:700; color:var(--ios-text-muted);">
                    ${pCalc.weights.map((w) => Math.round(w * 100) + "%").join(" / ")}
                  </span>
                </button>
              `;
              })
              .join("")}
          </div>
        </div>

        <!-- Widget 2: Thanh kéo Cân bằng Đôi 6 Cặp -->
        <div class="bento-widget col-7">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c1">🎚️</span>
                Thanh Kéo Cân Bằng Đôi (6 Cặp So Sánh)
              </div>
              <div class="widget-desc">Kéo về phía tiêu chí nào thì tiêu chí đó được ưu tiên cao hơn</div>
            </div>
            <button type="button" id="btn-test-inconsistent" class="ios-btn ios-btn-secondary ios-btn-sm">
              Thử tạo mâu thuẫn (CR ≥ 10%)
            </button>
          </div>

          <div class="ahp-pair-list">
            ${pairs
              .map(([i, j]) => {
                const ci = criteria[i];
                const cj = criteria[j];
                const mi = CRIT_META[ci.code];
                const mj = CRIT_META[cj.code];
                const curVal = state.ahpMatrix[i][j];
                const ratios = getPairRatios(curVal);
                const stepIdx = ratios.findIndex((ratio) => Math.abs(ratio - curVal) < 1e-8);
                const summary = escapeHtml(formatPairwiseSummary(curVal, ci.short_name, cj.short_name));
                return `
                <div class="ahp-pair-card">
                  <div class="ahp-pair-top">
                    <span style="color:${mi.hex};">${mi.icon} ${ci.code}: ${escapeHtml(ci.short_name)}</span>
                    <span class="pairwise-summary" style="font-size:11.5px; color:var(--ios-text-sec); font-weight:600;">
                      ${summary}
                    </span>
                    <span style="color:${mj.hex};">${cj.code}: ${escapeHtml(cj.short_name)} ${mj.icon}</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="${ratios.length - 1}"
                    step="1"
                    value="${stepIdx}"
                    class="ahp-dual-slider"
                    data-row="${i}"
                    data-col="${j}"
                    data-ratios="${ratios.join(",")}"
                    aria-label="${escapeHtml(ci.short_name)} và ${escapeHtml(cj.short_name)}"
                    aria-valuetext="${summary}"
                  />
                </div>
              `;
              })
              .join("")}
          </div>
        </div>

        <!-- Widget 3: Đồng hồ Vòng cung CR & Trọng số -->
        <div class="bento-widget col-5" data-ahp-live="summary">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill ${ahp.is_consistent ? "tone-c2" : "pill-danger"}">🧭</span>
                Độ Nhất quán & Trọng số Đầu ra
              </div>
              <div class="widget-desc">λ_max = ${ahp.lambda_max.toFixed(4)} • CI = ${ahp.ci.toFixed(4)} • RI = 0.90</div>
            </div>
            <span class="ios-pill ${ahp.is_consistent ? "pill-success" : "pill-danger"}">
              ${ahp.is_consistent ? "Hợp lệ" : "Mâu thuẫn"}
            </span>
          </div>

          ${buildCRGaugeSVG(ahp.cr, ahp.is_consistent)}

          ${
            !ahp.is_consistent && ahp.inconsistency_hints.length > 0
              ? `
              <div style="background:var(--ios-danger-bg); border:1px solid rgba(255,59,48,0.3); border-radius:16px; padding:12px 14px; margin-bottom:14px;">
                <div style="font-weight:700; font-size:12.5px; color:var(--ios-danger); margin-bottom:6px;">
                  Ma trận đang mâu thuẫn. Chỉnh tỷ lệ để CR xuống dưới 10%.
                </div>
                <button type="button" class="ios-btn ios-btn-primary ios-btn-sm" id="btn-balance-ahp">Sửa tự động 1 chạm</button>
                ${ahp.inconsistency_hints
                  .map(
                    (h) => `
                  <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; font-size:12px; margin-top:6px;">
                    <span>${escapeHtml(h.message)}</span>
                    <button type="button" class="ios-btn ios-btn-primary ios-btn-sm btn-fix-ahp"
                      data-row="${h.row_index}" data-col="${h.col_index}" data-val="${h.suggested_value}">
                      Sửa ${h.suggested_value}
                    </button>
                  </div>
                `
                  )
                  .join("")}
              </div>
            `
              : ""
          }

          <div class="weight-segmented-bar">
            <div class="w-seg-c1" style="width:${(ahp.weights[0] * 100).toFixed(1)}%;"></div>
            <div class="w-seg-c2" style="width:${(ahp.weights[1] * 100).toFixed(1)}%;"></div>
            <div class="w-seg-c3" style="width:${(ahp.weights[2] * 100).toFixed(1)}%;"></div>
            <div class="w-seg-c4" style="width:${(ahp.weights[3] * 100).toFixed(1)}%;"></div>
          </div>

          <div style="display:flex; flex-direction:column; gap:8px; margin-top:12px;">
            ${criteria
              .map((c, i) => {
                const m = CRIT_META[c.code];
                return `
                <div class="weight-legend-item">
                  <span><span class="dot-c" style="background:${m.dot};"></span><strong>${c.code}</strong>: ${escapeHtml(c.name)}</span>
                  <span style="font-size:14px; font-weight:800; color:${m.hex};">${(ahp.weights[i] * 100).toFixed(2)}%</span>
                </div>
              `;
              })
              .join("")}
          </div>
        </div>

        <!-- Widget 4: Bảng Ma trận 4x4 Chính xác -->
        <div class="bento-widget col-12" data-ahp-live="matrix">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c4">🔢</span>
                Ma trận So sánh Cặp Saaty 4×4 & Ma trận Chuẩn hóa Cột
              </div>
              <div class="widget-desc">Đồng bộ 2 chiều với thanh kéo cân bằng phía trên</div>
            </div>
          </div>

          <div class="ios-table-wrap">
            <table class="ios-table">
              <thead>
                <tr>
                  <th style="text-align:left;">Tiêu chí</th>
                  ${criteria.map((c) => `<th>${c.code}: ${escapeHtml(c.short_name)}</th>`).join("")}
                  <th>Trọng số w_i</th>
                  <th>λ_i = (A·w)_i / w_i</th>
                </tr>
              </thead>
              <tbody>
                ${criteria
                  .map(
                    (rc, i) => `
                  <tr>
                    <td style="text-align:left; font-weight:700;">${rc.code}: ${escapeHtml(rc.short_name)} (${rc.type})</td>
                    ${criteria
                      .map((cc, j) => {
                        const val = state.ahpMatrix[i][j];
                        if (i === j) return `<td style="font-weight:800; background:var(--ios-inset);">1.000</td>`;
                        if (i < j) {
                          return `
                            <td>
                              <select class="ios-select saaty-select" data-row="${i}" data-col="${j}"
                                aria-label="${escapeHtml(rc.short_name)} so với ${escapeHtml(cc.short_name)}"
                                style="width:auto; background:var(--c1-bg); color:var(--c1-text); padding:4px 8px; border-radius:8px; text-align:center;">
                                ${getPairRatios(val).reverse().map((ratio) => {
                                  const sel = Math.abs(ratio - val) < 1e-8;
                                  const label = ratio < 1 ? `1/${Number((1 / ratio).toFixed(3))}` : Number(ratio.toFixed(4));
                                  return `<option value="${ratio}" ${sel ? "selected" : ""}>${label}</option>`;
                                }).join("")}
                              </select>
                            </td>
                          `;
                        }
                        return `<td style="color:var(--ios-text-muted); font-family:monospace;">${Number(val).toFixed(4)}</td>`;
                      })
                      .join("")}
                    <td style="font-weight:800; color:var(--c1-color);">${(ahp.weights[i] * 100).toFixed(2)}%</td>
                    <td>${ahp.consistency_vector[i].toFixed(4)}</td>
                  </tr>
                `
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
          <div class="ios-table-wrap" style="margin-top:14px">
            <table class="ios-table">
              <caption>Ma trận AHP chuẩn hóa theo cột</caption>
              <thead><tr><th scope="col">Tiêu chí</th>${criteria.map((c) => `<th scope="col">${c.code}</th>`).join("")}</tr></thead>
              <tbody>${ahp.normalized_matrix.map((row, index) => `
                <tr><th scope="row">${criteria[index].code}</th>${row.map((value) => `<td>${value.toFixed(4)}</td>`).join("")}</tr>
              `).join("")}</tbody>
            </table>
          </div>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // TRANG 4: GỢI Ý VIỆC LÀM & PHÂN TÍCH ĐA CHIỀU (JOB MATCHES)
  // =========================================================================
  function renderJobInspector(selectedJob, top1Job) {
    return `
              <div class="bento-widget">
                <div class="widget-head">
                  <div>
                    <div class="widget-title">Phân tích Hạng #${selectedJob.topsis.rank} — ${escapeHtml(selectedJob.company_short)}</div>
                    <div class="widget-desc">${escapeHtml(selectedJob.title)} (${selectedJob.job_code})</div>
                  </div>
                  <span class="ios-pill tone-c1">C* ${selectedJob.topsis.c_star.toFixed(4)}</span>
                </div>

                ${buildRadar4ChartSVG(selectedJob, top1Job)}

                <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:12px;">
                  <div class="ios-field" style="text-align:center;">
                    <span style="font-size:11px; color:var(--ios-text-muted); font-weight:700;">KHOẢNG CÁCH TỚI A+ (D+)</span>
                    <strong style="font-size:16px; color:var(--ios-success);">${selectedJob.topsis.d_plus.toFixed(5)}</strong>
                  </div>
                  <div class="ios-field" style="text-align:center;">
                    <span style="font-size:11px; color:var(--ios-text-muted); font-weight:700;">KHOẢNG CÁCH TỚI A- (D-)</span>
                    <strong style="font-size:16px; color:var(--c1-color);">${selectedJob.topsis.d_minus.toFixed(5)}</strong>
                  </div>
                </div>

                <div class="ios-field" style="margin-top:12px;">
                  <span style="font-size:11px; font-weight:700; color:var(--c4-color);">CÔNG THỨC ĐIỂM HỒ SƠ C4:</span>
                  <div style="font-family:monospace; font-size:12.5px; font-weight:700; margin-top:2px;">
                    ${escapeHtml(selectedJob.evaluation.profile_breakdown.formula_text)}
                  </div>
                </div>

                <ul style="list-style:none; display:flex; flex-direction:column; gap:6px; margin-top:12px; font-size:12.5px;">
                  ${selectedJob.decision_explanation.strengths
                    .map((st) => `<li style="color:var(--c2-text);">✓ ${escapeHtml(st)}</li>`)
                    .join("")}
                  ${selectedJob.decision_explanation.warnings
                    .map((w) => `<li style="color:var(--c3-text);">• ${escapeHtml(w)}</li>`)
                    .join("")}
                </ul>
              </div>

              <div class="bento-widget">
                <div class="widget-head">
                  <div>
                    <div class="widget-title">Kỹ năng Tin Yêu cầu (${selectedJob.evaluation.skill_analysis.matched_count}/${selectedJob.evaluation.skill_analysis.total_required})</div>
                    <div class="widget-desc">
                      Trọng số đạt: ${selectedJob.evaluation.skill_analysis.earned_weight} / ${selectedJob.evaluation.skill_analysis.total_weight}
                      • YC: GPA ≥ ${selectedJob.min_gpa}, NN bậc ${selectedJob.min_english_tier}, KN ≥ ${selectedJob.min_exp_months} tháng
                    </div>
                  </div>
                </div>

                <div style="display:flex; flex-direction:column; gap:8px;">
                  ${
                    selectedJob.evaluation.skill_analysis.total_required === 0
                      ? `<div class="ios-field tone-c2" style="font-weight:700;">✓ Tin thực tập không yêu cầu kỹ năng cứng (mặc định C1 = 100%).</div>`
                      : ""
                  }
                  ${selectedJob.evaluation.skill_analysis.matched_skills
                    .map(
                      (sk) => `
                    <div class="ios-field" style="flex-direction:row; justify-content:space-between; align-items:center; background:var(--c2-bg);">
                      <span style="font-weight:700; font-size:12.5px; color:var(--c2-text);">✓ ${escapeHtml(sk.skill_name)}</span>
                      <span class="ios-pill ${sk.is_mandatory ? "pill-danger" : "tone-c1"}">${sk.is_mandatory ? "Bắt buộc (2)" : "Ưu tiên (1)"}</span>
                    </div>
                  `
                    )
                    .join("")}
                  ${selectedJob.evaluation.skill_analysis.missing_skills
                    .map(
                      (sk) => `
                    <div class="ios-field" style="flex-direction:row; justify-content:space-between; align-items:center; background:var(--c3-bg);">
                      <span style="font-weight:700; font-size:12.5px; color:var(--c3-text);">○ ${escapeHtml(sk.skill_name)}</span>
                      <span class="ios-pill tone-c3">${sk.is_mandatory ? "Bắt buộc (2)" : "Cộng điểm (1)"}</span>
                    </div>
                  `
                    )
                    .join("")}
                </div>
              </div>
    `;
  }

  function renderJobsPage() {
    const res = state.dssResult;
    if (!res.ahp.is_consistent) return renderAhpWarning("Gợi ý việc làm");
    const fr = res.filter_report;
    const jobs = res.ranked_jobs || [];
    const selectedJob = jobs.find((j) => j.id === state.selectedJobId) || jobs[0] || null;
    const top1Job = jobs[0] || null;
    const nonZeroReasons = Object.entries(fr.reason_counts || {}).filter(([, cnt]) => cnt > 0);

    return `
      <div class="stage-top-bar">
        <div>
          <div class="stage-eyebrow">Kết quả Xếp hạng TOPSIS & SAW</div>
          <h2 class="stage-title">Gợi ý việc làm (${fr.eligible_count} vị trí)</h2>
          <p class="stage-subtitle">Địa chỉ tính từ: <strong>${escapeHtml(res.student.full_address)}</strong> • Bán kính: ≤ ${fr.max_radius_km} km</p>
          ${fr.allow_soft_mismatch ? '<p class="widget-desc">Đang xem mở rộng. Tin thiếu yêu cầu tuyển dụng có nhãn cảnh báo.</p>' : ""}
        </div>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
          <button type="button" id="btn-open-rejected-sheet" class="ios-btn ios-btn-secondary">
            📋 Lý do loại tin (${fr.rejected_count})
          </button>
          <button type="button" class="ios-btn ios-btn-tinted btn-goto-page" data-page="math">
            📐 Xem ma trận toán học
          </button>
        </div>
      </div>

      ${
        nonZeroReasons.length > 0
          ? `
        <div class="bento-widget" style="padding:14px 18px; display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap;">
          <div style="display:flex; flex-wrap:wrap; gap:6px; align-items:center;">
            <span style="font-size:12px; font-weight:700; color:var(--ios-text-muted); margin-right:4px;">Tóm tắt lọc:</span>
            ${nonZeroReasons
              .slice(0, 4)
              .map(
                ([code, cnt]) => `
              <span class="ios-pill pill-neutral">
                ${escapeHtml(fr.reason_labels[code] || code)}: <strong style="color:var(--ios-danger);">${cnt}</strong>
              </span>
            `
              )
              .join("")}
          </div>
          <button type="button" class="ios-btn ios-btn-tinted ios-btn-sm" id="btn-open-rejected-sheet-2">
            Chi tiết từng tin →
          </button>
        </div>
      `
          : ""
      }

      ${
        jobs.length === 0
          ? `
        <div class="bento-widget" style="text-align:center; padding:44px 28px;">
          <div style="font-size:38px; margin-bottom:10px;">🔍</div>
          <h3 style="font-size:19px; font-weight:800; margin-bottom:8px;">
            Chưa có tin tuyển dụng nào thỏa mãn đồng thời mọi điều kiện lọc (0 tin)
          </h3>
          <p style="color:var(--ios-text-sec); max-width:620px; margin:0 auto 20px;">
            Hệ thống giữ nguyên tiêu chuẩn bạn đã đặt. Bạn có thể tích thêm kỹ năng đang có, mở rộng bán kính hoặc sang Phòng Lab What-If để xem học thêm kỹ năng nào sẽ mở khóa nhiều việc nhất.
          </p>
          <div style="display:flex; justify-content:center; gap:12px; flex-wrap:wrap;">
            <button type="button" class="ios-btn ios-btn-primary btn-goto-page" data-page="profile">Chỉnh Hồ sơ & Kỹ năng</button>
            <button type="button" class="ios-btn ios-btn-secondary btn-goto-page" data-page="whatif">Mở Phòng Lab What-If</button>
          </div>
        </div>
      `
          : `
        <div class="jobs-master-detail">
          <!-- Cột Trái: Danh sách Thẻ Việc làm iOS -->
          <div style="display:flex; flex-direction:column; gap:14px;">
            ${jobs
              .map((job) => {
                const rk = job.topsis.rank;
                const cv = job.evaluation.criteria_values;
                const dist = job.evaluation.distance_info;
                const isSel = selectedJob && job.id === selectedJob.id;
                const topCls = rk <= 3 ? `top-${rk}` : "";

                return `
                <article class="ios-job-card ${isSel ? "selected" : ""}" data-job-id="${job.id}" tabindex="0" role="button"
                  aria-current="${Boolean(isSel)}" aria-label="Xem chi tiết ${escapeHtml(job.title)}">
                  <div class="job-card-header">
                    <div style="display:flex; gap:13px; min-width:0; flex:1;">
                      <div class="job-rank-badge ${topCls}">#${rk}</div>
                      <div style="min-width:0; flex:1;">
                        <h3 style="font-size:15.5px; font-weight:800; line-height:1.3;">${escapeHtml(job.title)}</h3>
                        <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:6px;">
                          <span class="ios-pill tone-c1">${escapeHtml(job.company_short)}</span>
                          <span class="ios-pill tone-c4">${job.level}</span>
                          <span class="ios-pill tone-c2">${job.work_mode}</span>
                          <span class="ios-pill pill-neutral">SAW #${job.topsis.saw_rank}</span>
                            ${job.soft_warnings?.length ? '<span class="ios-pill tone-c3">Thiếu yêu cầu tuyển dụng</span>' : ""}
                        </div>
                        <div style="font-size:12.5px; color:var(--ios-text-sec); margin-top:8px; line-height:1.45;">
                          🏢 ${escapeHtml(job.full_office_address)}<br/>
                          📍 Khoảng cách văn phòng: <strong>${dist.office_distance_km_display} km</strong>
                          <span class="est-badge">Ước tính</span>
                          ${
                            dist.is_over_50km
                              ? `<span class="ios-pill tone-c3" style="margin-left:5px; padding:1px 8px;">&gt; 50 km • Chỉ xét Remote</span>`
                              : ""
                          }
                        </div>
                      </div>
                    </div>
                    ${buildMiniScoreRingSVG(job.topsis.c_star)}
                  </div>

                  <div class="crit-bento-pills">
                    <div class="crit-pill-box tone-c1">
                      <div class="cp-label">⚡ C1 Kỹ năng</div>
                      <div class="cp-val">${cv.C1}%</div>
                    </div>
                    <div class="crit-pill-box tone-c2">
                      <div class="cp-label">💰 C2 Lương TB</div>
                      <div class="cp-val">${cv.C2} tr</div>
                    </div>
                    <div class="crit-pill-box tone-c3">
                      <div class="cp-label">📍 C3 Đi lại</div>
                      <div class="cp-val">${cv.C3} km</div>
                    </div>
                    <div class="crit-pill-box tone-c4">
                      <div class="cp-label">🎓 C4 Hồ sơ</div>
                      <div class="cp-val">${cv.C4}/10</div>
                    </div>
                  </div>
                </article>
              `;
              })
              .join("")}
          </div>

          ${selectedJob ? `
            <div class="sticky-inspector desktop-job-inspector">
              ${renderJobInspector(selectedJob, top1Job)}
            </div>
          ` : ""}
        </div>
      `
      }
    `;
  }

  // =========================================================================
  // TRANG 5: PHÒNG LAB MÔ PHỎNG WHAT-IF (CAREER LAB)
  // =========================================================================
  function renderWhatIfPage() {
    if (!state.dssResult.ahp.is_consistent) return renderAhpWarning("Mô phỏng What-If");
    const roadmap = state.dssResult.skill_gap_roadmap || [];
    const wif = state.whatIfResult;
    const comparisons = wif ? wif.comparison : [];
    const hypotheticalMonths = state.whatIfInternMonths ?? state.student.internship_months;

    return `
      <div class="stage-top-bar">
        <div>
          <div class="stage-eyebrow">Phân tích Độ nhạy & Lộ trình Học tập</div>
          <h2 class="stage-title">Phòng Lab Mô phỏng What-If</h2>
          <p class="stage-subtitle">Thử tích thêm kỹ năng hoặc nâng ngoại ngữ để xem những công việc nào sẽ mới đủ điều kiện mở khóa.</p>
        </div>
        <button type="button" id="btn-reset-whatif" class="ios-btn ios-btn-secondary">
          ↺ Đặt lại kịch bản gốc
        </button>
      </div>

      <div class="bento-grid">
        <!-- Cột trái -->
        <div class="bento-widget col-5">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c1">🧪</span>
                Chọn Kỹ năng Giả định Học thêm
              </div>
              <div class="widget-desc">Mô phỏng bổ sung kỹ năng và xem tin nào mới đủ tất cả điều kiện.</div>
            </div>
            <span class="ios-pill tone-c1">+${state.whatIfAddedSkillIds.size}</span>
          </div>

          <div style="display:flex; flex-direction:column; gap:8px; margin-bottom:18px;">
            ${
              roadmap.length === 0
                ? `<div class="ios-field">Chưa có kỹ năng được đề xuất theo bộ lọc hiện tại.</div>`
                : roadmap
                    .map((sk) => {
                      const added = state.whatIfAddedSkillIds.has(Number(sk.skill_id));
                      return `
                      <button type="button" class="ios-skill-pill btn-whatif-pill ${added ? "selected" : ""}" data-skill-id="${sk.skill_id}"
                        aria-pressed="${added}" style="width:100%; text-align:left;">
                        <span class="skill-check-circle" aria-hidden="true">${added ? "✓" : "+"}</span>
                        <span>
                          <span style="display:block; font-weight:700;">${escapeHtml(sk.skill_name)}</span>
                          <span style="display:block; font-size:11px;">
                            Bắt buộc ở <strong>${sk.unlocks_mandatory_jobs}</strong> tin · Ưu tiên ở ${sk.boosts_optional_jobs} tin
                          </span>
                        </span>
                      </button>
                    `;
                    })
                    .join("")
            }
          </div>

          <div class="ios-form-grid">
            <div class="ios-field full">
              <label for="sel-whatif-eng">BẬC NGOẠI NGỮ GIẢ ĐỊNH (GỐC: BẬC ${state.student.english_tier})</label>
              <select id="sel-whatif-eng" class="ios-select">
                ${ENGLISH_TIERS.map(
                  (e) => `<option value="${e.tier}" ${Number(state.whatIfEnglishTier || state.student.english_tier) === e.tier ? "selected" : ""}>${e.label}</option>`
                ).join("")}
              </select>
            </div>
            <div class="ios-field full">
              <label for="inp-whatif-exp"><span>KINH NGHIỆM GIẢ ĐỊNH (GỐC: ${state.student.internship_months} THÁNG)</span> <strong id="whatif-exp-value">${hypotheticalMonths} tháng</strong></label>
              <input id="inp-whatif-exp" type="range" min="0" max="${Math.max(24, state.student.internship_months)}" step="1" value="${hypotheticalMonths}" class="ios-range" />
            </div>
          </div>
        </div>

        <!-- Cột phải -->
        <div class="bento-widget col-7">
          <div class="widget-head">
            <div>
              <div class="widget-title">
                <span class="widget-icon-pill tone-c2">🚀</span>
                Biến động Thứ hạng & Việc làm Mới Đủ Điều Kiện
              </div>
              <div class="widget-desc">
                Việc đủ điều kiện trước và sau <strong>${wif ? wif.baseline_eligible_count : 0}</strong> →
                <strong style="color:var(--ios-success);">${wif ? wif.simulated_eligible_count : 0} vị trí</strong>
              </div>
            </div>
            ${
              wif && wif.newly_eligible_count > 0
                ? `<span class="ios-pill pill-success">🆕 +${wif.newly_eligible_count} Mới đủ điều kiện</span>`
                : ""
            }
          </div>

          <div class="ios-table-wrap">
            <table class="ios-table">
              <thead>
                <tr>
                  <th>Hạng mới</th>
                  <th>Trạng thái</th>
                  <th style="text-align:left;">Vị trí & Văn phòng</th>
                  <th>C1 Kỹ năng</th>
                  <th>Khoảng cách</th>
                  <th>C* (Cũ → Mới)</th>
                </tr>
              </thead>
              <tbody>
                ${comparisons.length === 0 ? '<tr><td colspan="6">Kịch bản này chưa có việc đủ điều kiện.</td></tr>' : comparisons
                  .map((row) => {
                    let badge = `<span class="ios-pill pill-neutral">Giữ #${row.new_rank}</span>`;
                    if (row.newly_eligible) {
                      badge = `<span class="ios-pill pill-success">🆕 Mới đủ điều kiện</span>`;
                    } else if (row.rank_delta > 0) {
                      badge = `<span class="ios-pill tone-c1">▲ +${row.rank_delta} bậc (từ #${row.old_rank})</span>`;
                    } else if (row.rank_delta < 0) {
                      badge = `<span class="ios-pill tone-c3">▼ -${Math.abs(row.rank_delta)} bậc (từ #${row.old_rank})</span>`;
                    }
                    return `
                    <tr>
                      <td style="font-weight:800;">#${row.new_rank}</td>
                      <td>${badge}</td>
                      <td style="text-align:left;">
                        <div style="font-weight:700;">${escapeHtml(row.title)}</div>
                        <div style="font-size:11px; color:var(--ios-text-muted);">${escapeHtml(row.office_name)} • ${row.work_mode}</div>
                      </td>
                      <td>
                        ${row.old_skill_score !== null ? row.old_skill_score + "%" : "—"} →
                        <strong style="color:var(--c1-color);">${row.new_skill_score}%</strong>
                      </td>
                      <td>${row.distance_km} km <span class="est-badge">Ước tính</span></td>
                      <td>
                        ${row.old_c_star !== null ? row.old_c_star.toFixed(3) : "—"} →
                        <strong>${row.new_c_star.toFixed(3)}</strong>
                      </td>
                    </tr>
                  `;
                  })
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // TRANG 6: CHI TIẾT TOÁN HỌC (MATH INSPECTOR)
  // =========================================================================
  function renderMathPage() {
    if (!state.dssResult.ahp.is_consistent) return renderAhpWarning("Chi tiết toán học");
    const m = state.dssResult.topsis_matrices;
    const rows = m.inspector_rows || [];
    const codes = m.criteria_codes || ["C1", "C2", "C3", "C4"];

    return `
      <div class="stage-top-bar">
        <div>
          <div class="stage-eyebrow">Giải trình Thuật toán Minh bạch (White-box DSS)</div>
          <h2 class="stage-title">Công thức & Ma trận Trung gian TOPSIS / SAW</h2>
          <p class="stage-subtitle">Toàn bộ các bước chuẩn hóa Euclid, nhân trọng số AHP, giải pháp lý tưởng A+/A- và đối chiếu thứ hạng SAW.</p>
        </div>
      </div>

      <div class="bento-grid">
        <div class="bento-widget col-12">
          <div class="crit-bento-pills" style="margin-top:0;">
            <div class="crit-pill-box tone-c1">
              <div class="cp-label">C1 — KỸ NĂNG (+)</div>
              <div style="font-size:12px; font-weight:700; margin-top:4px;">100 × Σ(w_k·x_k) / Σ(w_k)</div>
            </div>
            <div class="crit-pill-box tone-c2">
              <div class="cp-label">C2 — LƯƠNG TB (+)</div>
              <div style="font-size:12px; font-weight:700; margin-top:4px;">(salary_min + salary_max) / 2</div>
            </div>
            <div class="crit-pill-box tone-c3">
              <div class="cp-label">C3 — KHOẢNG CÁCH (-)</div>
              <div style="font-size:12px; font-weight:700; margin-top:4px;">Haversine × 1,25 (Remote = 0)</div>
            </div>
            <div class="crit-pill-box tone-c4">
              <div class="cp-label">C4 — HỒ SƠ (+)</div>
              <div style="font-size:12px; font-weight:700; margin-top:4px;">0,2NN + 0,25KN + 0,15GPA + 0,4Ngành</div>
            </div>
          </div>
          <p class="widget-desc" style="margin-top:12px;">
            TOPSIS: rᵢⱼ = xᵢⱼ / √Σxᵢⱼ² · vᵢⱼ = wⱼrᵢⱼ · Dᵢ⁺/Dᵢ⁻ là khoảng cách Euclid đến A⁺/A⁻ · C*ᵢ = Dᵢ⁻ / (Dᵢ⁺ + Dᵢ⁻).
            SAW cộng các điểm chuẩn hóa min–max sau khi nhân trọng số.
          </p>
        </div>

        <div class="bento-widget col-12">
          <div class="widget-head">
            <div class="widget-title">1. Mẫu số Chuẩn Euclid, Trọng số AHP (W) và Giải pháp Lý tưởng (A+, A-)</div>
          </div>
          <div class="ios-table-wrap">
            <table class="ios-table">
              <thead>
                <tr>
                  <th style="text-align:left;">Tham số</th>
                  ${codes.map((c, idx) => `<th>${c} (${m.criteria_types[idx]})</th>`).join("")}
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td style="text-align:left; font-weight:700;">Chuẩn cột √(Σ x_ij²)</td>
                  ${m.column_norms.map((v) => `<td>${Number(v).toFixed(4)}</td>`).join("")}
                </tr>
                <tr>
                  <td style="text-align:left; font-weight:700;">Trọng số AHP (w_j)</td>
                  ${m.weights.map((w) => `<td style="font-weight:800; color:var(--c1-color);">${Number(w).toFixed(4)}</td>`).join("")}
                </tr>
                <tr>
                  <td style="text-align:left; font-weight:700; color:var(--ios-success);">Lý tưởng tốt (A+)</td>
                  ${codes.map((_, i) => `<td style="font-weight:700; color:var(--ios-success);">${m.ideal_best[i] == null ? "—" : Number(m.ideal_best[i]).toFixed(6)}</td>`).join("")}
                </tr>
                <tr>
                  <td style="text-align:left; font-weight:700; color:var(--ios-danger);">Lý tưởng xấu (A-)</td>
                  ${codes.map((_, i) => `<td style="font-weight:700; color:var(--ios-danger);">${m.ideal_worst[i] == null ? "—" : Number(m.ideal_worst[i]).toFixed(6)}</td>`).join("")}
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="bento-widget col-12">
          <div class="widget-head">
            <div class="widget-title">2. Ma trận X, R, V và kết quả TOPSIS / SAW</div>
          </div>
          <div class="ios-table-wrap">
            <table class="ios-table">
              <thead>
                <tr>
                  <th>Hạng</th>
                  <th>Mã tin</th>
                  <th style="text-align:left;">Vị trí & Văn phòng</th>
                  ${codes.map((c) => `<th>${c}</th>`).join("")}
                  ${codes.map((c) => `<th>r_${c}</th>`).join("")}
                  ${codes.map((c) => `<th>v_${c}</th>`).join("")}
                  <th>D+</th>
                  <th>D-</th>
                  <th>C*</th>
                  <th>SAW</th>
                  <th>Hạng SAW</th>
                </tr>
              </thead>
              <tbody>
                ${rows.length === 0 ? `<tr><td colspan="${8 + 3 * codes.length}">Chưa có việc đủ điều kiện để lập ma trận TOPSIS.</td></tr>` : rows
                  .map(
                    (r) => `
                  <tr>
                    <td style="font-weight:800;">#${r.rank}</td>
                    <td><code>${r.job_code}</code></td>
                    <td style="text-align:left; font-weight:600;">${escapeHtml(r.title)} (${escapeHtml(r.office_name)})</td>
                    ${r.raw.map((v) => `<td>${Number(v).toFixed(2)}</td>`).join("")}
                    ${r.normalized.map((v) => `<td>${Number(v).toFixed(4)}</td>`).join("")}
                    ${r.weighted.map((v) => `<td style="font-family:monospace;">${Number(v).toFixed(4)}</td>`).join("")}
                    <td style="color:var(--ios-danger);">${r.d_plus.toFixed(4)}</td>
                    <td style="color:var(--ios-success);">${r.d_minus.toFixed(4)}</td>
                    <td style="font-weight:800; color:var(--c1-color);">${r.c_star.toFixed(4)}</td>
                    <td>${r.saw_score.toFixed(4)}</td>
                    <td>#${r.saw_rank}</td>
                  </tr>
                `
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // iOS SHEET MODAL CHO DANH SÁCH TIN BỊ LOẠI
  // =========================================================================
  function renderSheet(title, subtitle, body, className = "") {
    return `
      <dialog id="active-sheet" class="sheet-dialog ${className}" aria-labelledby="sheet-title">
        <div class="ios-sheet">
          <div class="sheet-grabber" aria-hidden="true"></div>
          <div class="sheet-header">
            <div>
              <h3 id="sheet-title">${escapeHtml(title)}</h3>
              <p class="widget-desc">${escapeHtml(subtitle)}</p>
            </div>
            <button type="button" class="ios-btn ios-btn-secondary ios-btn-sm" data-sheet-close autofocus>Đóng</button>
          </div>
          <div class="sheet-body">${body}</div>
        </div>
      </dialog>
    `;
  }

  function renderAhpWarning(title = "Cần chỉnh trọng số AHP") {
    const cr = (state.dssResult.ahp.cr * 100).toFixed(1);
    return `
      <section class="bento-widget" role="status">
        <h2 class="widget-title">${title}</h2>
        <p class="widget-desc" style="margin:8px 0 12px;">CR đang ở mức ${cr}%. Đưa CR xuống dưới 10% để xem kết quả xếp hạng.</p>
        <button type="button" class="ios-btn ios-btn-primary btn-goto-page" data-page="ahp">Cân chỉnh AHP</button>
      </section>
    `;
  }

  function renderRejectedSheetModal() {
    const fr = state.dssResult.filter_report;
    const nonZeroReasons = Object.entries(fr.reason_counts || {}).filter(([, cnt]) => cnt > 0);
    const samples = fr.rejected_jobs_sample || [];
    const subtitle = samples.length < fr.rejected_count
      ? `Đang hiển thị ${samples.length} trong ${fr.rejected_count} tin bị loại.`
      : "Lý do cụ thể của từng tin bị loại.";

    return renderSheet(`${fr.rejected_count} tin chưa đủ điều kiện`, subtitle, `
            <div style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:16px;">
              ${nonZeroReasons
                .map(
                  ([code, cnt]) => `
                <span class="ios-pill pill-danger">
                  ${escapeHtml(fr.reason_labels[code] || code)}: <strong>${cnt} tin</strong>
                </span>
              `
                )
                .join("")}
            </div>

            <div class="ios-table-wrap">
              <table class="ios-table">
                <thead>
                  <tr>
                    <th>Mã tin</th>
                    <th style="text-align:left;">Vị trí & Văn phòng</th>
                    <th>Hình thức</th>
                    <th>Khoảng cách</th>
                    <th style="text-align:left;">Lý do cụ thể bị loại</th>
                  </tr>
                </thead>
                <tbody>
                  ${samples
                    .map(
                      (rj) => `
                    <tr>
                      <td><code>${escapeHtml(rj.job_code)}</code></td>
                      <td style="text-align:left; font-weight:700;">${escapeHtml(rj.title)} (${escapeHtml(rj.office_name)})</td>
                      <td>${rj.work_mode}</td>
                      <td>${rj.distance_km} km <span class="est-badge">Ước tính</span></td>
                      <td style="text-align:left; color:var(--ios-danger);">${rj.reasons_text.map(escapeHtml).join("; ")}</td>
                    </tr>
                  `
                    )
                    .join("")}
                </tbody>
              </table>
            </div>
    `);
  }

  function renderActiveSheet() {
    if (state.openSheet === "rejected") return renderRejectedSheetModal();
    if (state.openSheet === "job") {
      const jobs = state.dssResult.ranked_jobs;
      const job = jobs.find((item) => item.id === state.selectedJobId);
      if (job) return renderSheet(job.title, job.full_office_address, renderJobInspector(job, jobs[0]), "job-detail-sheet");
    }
    return "";
  }

  function controlSelector(element) {
    if (!element || !element.closest("#dss-app-root")) return null;
    if (element.id) return `#${CSS.escape(element.id)}`;
    if (element.dataset.row && element.dataset.col) {
      const kind = element.classList.contains("ahp-dual-slider") ? ".ahp-dual-slider" : ".saaty-select";
      return `${kind}[data-row="${element.dataset.row}"][data-col="${element.dataset.col}"]`;
    }
    for (const key of ["skill-id", "job-id", "preset", "cat", "mode", "lv", "kw", "page"]) {
      const value = element.getAttribute(`data-${key}`);
      if (value === null) continue;
      const group = element.closest(".ios-mobile-dock") ? ".ios-mobile-dock " :
        element.closest(".ios-sidebar") ? ".ios-sidebar " : "#main-content ";
      return `${group}${element.localName}[data-${key}="${CSS.escape(value)}"]`;
    }
    return null;
  }

  function showSheet(kind, opener) {
    state.openSheet = kind;
    state.sheetOpener = controlSelector(opener);
    renderApp();
  }

  function closeSheet() {
    const opener = state.sheetOpener;
    state.openSheet = null;
    state.sheetOpener = null;
    renderApp();
    if (opener) document.querySelector(opener)?.focus({ preventScroll: true });
  }

  function updatePairwiseValue(row, col, value) {
    state.activeAhpPreset = null;
    state.ahpMatrix[row][col] = value;
    state.ahpMatrix[col][row] = 1 / value;
  }

  function updateAhpPreview(slider, row, col, value) {
    const criteria = state.dssResult.criteria;
    const summary = formatPairwiseSummary(value, criteria[row].short_name, criteria[col].short_name);
    slider.setAttribute("aria-valuetext", summary);
    slider.closest(".ahp-pair-card").querySelector(".pairwise-summary").textContent = summary;

    const preview = window.DSSClientEngine.calculateAHP(state.ahpMatrix, criteria.map((item) => item.code));
    const template = document.createElement("template");
    template.innerHTML = renderAhpPage(preview);
    for (const name of ["summary", "matrix"]) {
      const selector = `[data-ahp-live="${name}"]`;
      document.querySelector(selector).replaceWith(template.content.querySelector(selector));
    }
    document.querySelector("[data-ahp-apply]").disabled = !preview.is_consistent;
    document.querySelectorAll(".persona-bento-card.active").forEach((card) => {
      card.classList.remove("active");
      card.setAttribute("aria-pressed", "false");
    });
  }

  // =========================================================================
  // MAIN SHELL RENDER & EVENTS
  // =========================================================================
  function renderApp() {
    const root = document.getElementById("dss-app-root");
    if (!root || !state.dssResult) return;

    const res = state.dssResult;
    const stu = res.student;
    const fr = res.filter_report;
    const ahp = res.ahp;
    const allProfiles = getAllAvailableProfiles();
    const userProfiles = allProfiles.filter((p) => Number(p.is_sample) === 0);
    const sampleProfiles = allProfiles.filter((p) => Number(p.is_sample) === 1);
    const profileOptions = (profiles) => profiles.map((profile) => `
      <option value="${escapeHtml(profile._key)}" ${profile._key === state.selectedProfileKey ? "selected" : ""}>
        [${escapeHtml(profile.major_code)}] ${escapeHtml(profile.full_name)}
      </option>
    `).join("");
    const selectProfile = (id) => `
      <select id="${id}" class="sb-profile-select profile-select-control" aria-label="Chọn hồ sơ sinh viên" ${state.savingProfile ? "disabled" : ""}>
        ${state.isCreatingNew ? '<option value="new" selected>Đang tạo hồ sơ mới</option>' : ""}
        ${userProfiles.length ? `<optgroup label="Hồ sơ của bạn">${profileOptions(userProfiles)}</optgroup>` : ""}
        <optgroup label="Hồ sơ mẫu">${profileOptions(sampleProfiles)}</optgroup>
      </select>
    `;
    const themeToggle = (id) => `
      <button type="button" id="${id}" class="theme-toggle-btn btn-theme-toggle"
        aria-label="${state.theme === "dark" ? "Bật giao diện sáng" : "Bật giao diện tối"}">
        <span aria-hidden="true">${state.theme === "dark" ? "☀" : "☾"}</span>
      </button>
    `;

    const navItems = [
      { id: "overview", icon: "🏠", label: "Tổng quan", short: "Tổng quan", badge: "" },
      { id: "profile", icon: "👤", label: "Hồ sơ & Kỹ năng", short: "Hồ sơ", badge: `${(stu.skill_ids || []).length}` },
      { id: "ahp", icon: "⚖️", label: "Trọng số AHP", short: "AHP", badge: `${(ahp.cr * 100).toFixed(0)}%` },
      { id: "jobs", icon: "💼", label: "Gợi ý Việc làm", short: "Việc làm", badge: `${fr.eligible_count}` },
      {
        id: "whatif",
        icon: "🧪",
        label: "Phòng Lab What-If",
        short: "What-If",
        badge: state.whatIfResult && state.whatIfResult.newly_eligible_count > 0 ? `+${state.whatIfResult.newly_eligible_count}` : "",
      },
      { id: "math", icon: "📐", label: "Chi tiết Toán học", short: "Toán học", badge: "" },
    ];

    let stageHtml = "";
    if (state.activePage === "overview") stageHtml = renderOverviewPage();
    else if (state.activePage === "profile") stageHtml = renderProfilePage();
    else if (state.activePage === "ahp") stageHtml = renderAhpPage();
    else if (state.activePage === "jobs") stageHtml = renderJobsPage();
    else if (state.activePage === "whatif") stageHtml = renderWhatIfPage();
    else if (state.activePage === "math") stageHtml = renderMathPage();

    const focusTarget = controlSelector(document.activeElement);
    const animatePage = root.dataset.page !== state.activePage;
    root.dataset.page = state.activePage;
    root.innerHTML = `
      <div class="ios-app-shell">
        <header class="mobile-topbar">
          <div class="mobile-profile-entry">
            <span class="sb-app-icon" aria-hidden="true">HUST</span>
            ${selectProfile("mobile-student-select")}
          </div>
          <button type="button" id="btn-mobile-create" class="ios-btn ios-btn-secondary ios-btn-sm btn-create-profile"
            aria-label="Tạo hồ sơ mới" ${state.savingProfile ? "disabled" : ""}>+ Tạo hồ sơ</button>
          ${themeToggle("btn-mobile-theme")}
        </header>
        <!-- Floating iPadOS Sidebar -->
        <aside class="ios-sidebar">
          <div class="sb-brand-row">
            <div class="sb-brand-left">
              <div class="sb-app-icon">HUST</div>
              <div class="sb-brand-text">
                <h1>CareerDSS</h1>
                <span>Decision Support v2.0</span>
              </div>
            </div>
            ${themeToggle("btn-theme-toggle")}
          </div>

          <!-- Student Wallet Card -->
          <div class="sb-profile-wallet">
            <div class="sb-wallet-top">
              <div class="sb-avatar">${escapeHtml(getInitials(stu.full_name))}</div>
              <div class="sb-wallet-info">
                <div class="sb-wallet-name">${escapeHtml(stu.full_name)}</div>
                <div class="sb-wallet-meta">[${escapeHtml(stu.major_code)}] ${escapeHtml(stu.ward_name)}</div>
              </div>
            </div>

            ${selectProfile("header-student-select")}

            <button type="button" id="btn-sidebar-create" class="btn-ios-create btn-create-profile" ${state.savingProfile ? "disabled" : ""}>
              ➕ Tạo hồ sơ mới
            </button>
          </div>

          <!-- Navigation -->
          <nav class="sb-nav-group" aria-label="Điều hướng chính">
            <div class="sb-nav-label">Các mục chức năng</div>
            ${navItems
              .map(
                (item) => `
              <button type="button" class="sb-nav-btn btn-goto-page ${state.activePage === item.id ? "active" : ""}" data-page="${item.id}" aria-current="${state.activePage === item.id ? "page" : "false"}">
                <span class="sb-nav-left">
                  <span class="sb-nav-icon">${item.icon}</span>
                  <span>${item.label}</span>
                </span>
                ${item.badge ? `<span class="sb-nav-badge">${item.badge}</span>` : ""}
              </button>
            `
              )
              .join("")}
          </nav>

          <div class="sb-footer-status">
            <span><span class="live-dot"></span>${state.apiConnected ? "SQLite Live API" : "Offline Browser"}</span>
            <span>${state.snapshot.market_stats.total_jobs} tin</span>
          </div>
        </aside>

        <!-- Main Bento Stage -->
        <main class="ios-stage${animatePage ? " page-enter" : ""}" id="main-content">
          ${stageHtml}
        </main>
      </div>

      <!-- Mobile iOS Bottom Dock -->
      <nav class="ios-mobile-dock" aria-label="Điều hướng di động">
        ${navItems
          .map(
            (item) => `
          <button type="button" class="dock-btn btn-goto-page ${state.activePage === item.id ? "active" : ""}" data-page="${item.id}" aria-current="${state.activePage === item.id ? "page" : "false"}">
            <span style="font-size:16px;" aria-hidden="true">${item.icon}</span>
            <span>${item.short}</span>
          </button>
        `
          )
          .join("")}
      </nav>

      ${renderActiveSheet()}
    `;

    bindEvents();
    if (!state.openSheet && focusTarget) root.querySelector(focusTarget)?.focus({ preventScroll: true });
  }

  function bindEvents() {
    document.querySelectorAll(".btn-theme-toggle").forEach((button) => {
      button.addEventListener("click", () => {
        syncFormInputsIntoState();
        applyTheme(state.theme === "dark" ? "light" : "dark");
        renderApp();
      });
    });
    document.querySelectorAll(".btn-create-profile").forEach((button) => {
      button.addEventListener("click", openEmptyCreateProfileForm);
    });

    document.querySelectorAll(".profile-select-control").forEach((headerSelect) => {
      headerSelect.addEventListener("change", (e) => {
        const key = e.target.value;
        if (key === "new") return;
        const found = getAllAvailableProfiles().find((p) => p._key === key);
        if (found) applyProfileToState(found);
      });
    });

    document.querySelectorAll(".btn-goto-page").forEach((btn) => {
      btn.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.activePage = btn.getAttribute("data-page");
        window.scrollTo(0, 0);
        refreshDSS();
      });
    });

    document.querySelectorAll(".btn-spotlight-job").forEach((card) => {
      card.addEventListener("click", () => {
        state.selectedJobId = Number(card.getAttribute("data-job-id"));
        state.activePage = "jobs";
        window.scrollTo(0, 0);
        if (window.matchMedia("(max-width: 1180px)").matches) showSheet("job", card);
        else renderApp();
      });
    });
    document.querySelectorAll(".btn-spotlight-job, .ios-job-card").forEach((card) => {
      card.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          card.click();
        }
      });
    });

    // Profile Page Events
    const selMajor = document.getElementById("sel-major");
    if (selMajor) {
      selMajor.addEventListener("change", (e) => {
        syncFormInputsIntoState();
        state.student.major_code = e.target.value;
        refreshDSS();
      });
    }

    const inpGpa = document.getElementById("inp-gpa");
    if (inpGpa) {
      inpGpa.addEventListener("change", (e) => {
        syncFormInputsIntoState();
        state.student.gpa = Math.min(4.0, Math.max(0.0, Number(e.target.value) || 0));
        refreshDSS();
      });
    }

    const inpExp = document.getElementById("inp-exp");
    if (inpExp) {
      inpExp.addEventListener("change", (e) => {
        syncFormInputsIntoState();
        state.student.internship_months = Math.max(0, parseInt(e.target.value || "0", 10));
        refreshDSS();
      });
    }

    const selEng = document.getElementById("sel-english");
    if (selEng) {
      selEng.addEventListener("change", (e) => {
        syncFormInputsIntoState();
        state.student.english_tier = Number(e.target.value);
        refreshDSS();
      });
    }

    const inpLegacy = document.getElementById("inp-legacy-search");
    if (inpLegacy) {
      inpLegacy.addEventListener("input", (e) => {
        if (e.isComposing) return;
        syncFormInputsIntoState();
        state.legacyQuery = e.target.value;
        const { selectionStart, selectionEnd } = e.target;
        renderApp();
        const el = document.getElementById("inp-legacy-search");
        el.setSelectionRange(selectionStart, selectionEnd);
      });
    }

    document.querySelectorAll(".legacy-q-chip[data-kw]").forEach((chip) => {
      chip.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.legacyQuery = chip.getAttribute("data-kw");
        renderApp();
      });
    });

    document.querySelectorAll(".btn-pick-legacy").forEach((btn) => {
      btn.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.student.province_code = btn.getAttribute("data-prov");
        state.student.ward_code = btn.getAttribute("data-ward");
        state.legacyQuery = "";
        refreshDSS();
      });
    });

    const selProv = document.getElementById("sel-province");
    if (selProv) {
      selProv.addEventListener("change", (e) => {
        syncFormInputsIntoState();
        const newProv = e.target.value;
        state.student.province_code = newProv;
        const firstWard = state.snapshot.wards.find((w) => w.province_code === newProv);
        if (firstWard) state.student.ward_code = firstWard.code;
        refreshDSS();
      });
    }

    const selWard = document.getElementById("sel-ward");
    if (selWard) {
      selWard.addEventListener("change", (e) => {
        syncFormInputsIntoState();
        state.student.ward_code = e.target.value;
        refreshDSS();
      });
    }

    const inpMinSal = document.getElementById("inp-min-sal");
    if (inpMinSal) {
      inpMinSal.addEventListener("input", (e) => {
        state.constraints.min_expected_salary = Number(e.target.value);
        document.getElementById("min-sal-value").textContent = `${e.target.value} triệu/tháng`;
      });
      inpMinSal.addEventListener("change", () => { syncFormInputsIntoState(); refreshDSS(); });
    }

    const inpMaxRad = document.getElementById("inp-max-rad");
    if (inpMaxRad) {
      inpMaxRad.addEventListener("input", (e) => {
        state.constraints.max_radius_km = Number(e.target.value);
        document.getElementById("max-rad-value").textContent = `${e.target.value} km (≤ 50 km)`;
      });
      inpMaxRad.addEventListener("change", () => { syncFormInputsIntoState(); refreshDSS(); });
    }

    document.querySelectorAll(".btn-seg-mode").forEach((btn) => {
      btn.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.constraints.preferred_work_mode = btn.getAttribute("data-mode");
        refreshDSS();
      });
    });

    document.querySelectorAll(".btn-toggle-level").forEach((btn) => {
      btn.addEventListener("click", () => {
        syncFormInputsIntoState();
        const lv = btn.getAttribute("data-lv");
        const set = new Set(state.constraints.levels);
        if (set.has(lv) && set.size > 1) set.delete(lv);
        else set.add(lv);
        state.constraints.levels = ALL_LEVELS.filter((x) => set.has(x));
        refreshDSS();
      });
    });

    const chkSoft = document.getElementById("chk-soft-mismatch");
    if (chkSoft) {
      chkSoft.addEventListener("change", (e) => {
        syncFormInputsIntoState();
        state.constraints.allow_soft_mismatch = e.target.checked;
        refreshDSS();
      });
    }

    const btnSave = document.getElementById("btn-save-profile");
    if (btnSave) {
      btnSave.addEventListener("click", saveCurrentProfileAndRun);
    }

    const btnRunNow = document.getElementById("btn-run-now");
    if (btnRunNow) {
      btnRunNow.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.activePage = "jobs";
        window.scrollTo(0, 0);
        refreshDSS();
      });
    }

    document.querySelectorAll(".btn-skill-cat").forEach((btn) => {
      btn.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.activeSkillCategory = btn.getAttribute("data-cat");
        renderApp();
      });
    });

    const inpSkillSearch = document.getElementById("inp-skill-search");
    if (inpSkillSearch) {
      inpSkillSearch.addEventListener("input", (e) => {
        if (e.isComposing) return;
        syncFormInputsIntoState();
        state.skillSearchText = e.target.value;
        const { selectionStart, selectionEnd } = e.target;
        renderApp();
        const el = document.getElementById("inp-skill-search");
        el.setSelectionRange(selectionStart, selectionEnd);
      });
    }

    const btnClearSkills = document.getElementById("btn-clear-skills");
    if (btnClearSkills) {
      btnClearSkills.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.student.skill_ids = [];
        refreshDSS();
      });
    }

    document.querySelectorAll(".ios-skill-pill[data-skill-id]:not(.btn-whatif-pill)").forEach((pill) => {
      pill.addEventListener("click", () => {
        syncFormInputsIntoState();
        const sid = Number(pill.getAttribute("data-skill-id"));
        const set = new Set((state.student.skill_ids || []).map((x) => Number(x)));
        if (set.has(sid)) set.delete(sid);
        else set.add(sid);
        state.student.skill_ids = Array.from(set).sort((a, b) => a - b);
        refreshDSS();
      });
    });

    // AHP Page Events
    document.querySelectorAll(".persona-bento-card").forEach((card) => {
      card.addEventListener("click", () => {
        const key = card.getAttribute("data-preset");
        state.activeAhpPreset = key;
        state.ahpMatrix = clone(state.snapshot.ahp_presets[key].matrix);
        refreshDSS();
      });
    });

    document.querySelectorAll(".ahp-dual-slider").forEach((sl) => {
      sl.addEventListener("input", (e) => {
        const r = Number(sl.dataset.row);
        const c = Number(sl.dataset.col);
        const value = Number(sl.dataset.ratios.split(",")[Number(e.target.value)]);
        updatePairwiseValue(r, c, value);
        updateAhpPreview(sl, r, c, value);
      });
      sl.addEventListener("change", refreshDSS);
    });

    const stage = document.getElementById("main-content");
    stage.addEventListener("change", (event) => {
      const select = event.target;
      if (select.matches(".saaty-select")) {
        updatePairwiseValue(Number(select.dataset.row), Number(select.dataset.col), Number(select.value));
        refreshDSS();
      }
    });

    const btnIncon = document.getElementById("btn-test-inconsistent");
    if (btnIncon) {
      btnIncon.addEventListener("click", () => {
        updatePairwiseValue(0, 1, 7);
        updatePairwiseValue(1, 2, 6);
        updatePairwiseValue(0, 2, 1 / 5);
        refreshDSS();
      });
    }

    stage.addEventListener("click", (event) => {
      const fix = event.target.closest(".btn-fix-ahp");
      if (fix) {
        updatePairwiseValue(Number(fix.dataset.row), Number(fix.dataset.col), Number(fix.dataset.val));
        refreshDSS();
      }
      if (event.target.closest("#btn-balance-ahp")) {
        const { weights } = window.DSSClientEngine.calculateAHP(state.ahpMatrix);
        const maxRatio = Math.max(...weights) / Math.min(...weights);
        // Keep the ordering and all reciprocal ratios inside the Saaty scale.
        const scale = maxRatio > 9 ? Math.log(9) / Math.log(maxRatio) : 1;
        state.ahpMatrix = weights.map((left) => weights.map((right) => (left / right) ** scale));
        state.activeAhpPreset = null;
        refreshDSS();
      }
    });

    // Jobs Page & Sheet Modal
    ["btn-open-rejected-sheet", "btn-open-rejected-sheet-2"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener("click", () => showSheet("rejected", el));
      }
    });

    const dialog = document.getElementById("active-sheet");
    if (dialog) {
      dialog.querySelector("[data-sheet-close]").addEventListener("click", closeSheet);
      dialog.addEventListener("cancel", (event) => {
        event.preventDefault();
        closeSheet();
      });
      dialog.addEventListener("click", (event) => { if (event.target === dialog) closeSheet(); });
      dialog.showModal();
    }

    document.querySelectorAll(".ios-job-card").forEach((card) => {
      const selectJob = () => {
        state.selectedJobId = Number(card.getAttribute("data-job-id"));
        if (window.matchMedia("(max-width: 1180px)").matches) showSheet("job", card);
        else renderApp();
      };
      card.addEventListener("click", selectJob);
    });

    // What-If Page Events
    document.querySelectorAll(".btn-whatif-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        const sid = Number(pill.getAttribute("data-skill-id"));
        if (state.whatIfAddedSkillIds.has(sid)) state.whatIfAddedSkillIds.delete(sid);
        else state.whatIfAddedSkillIds.add(sid);
        recomputeWhatIf();
        renderApp();
      });
    });

    const selWifEng = document.getElementById("sel-whatif-eng");
    if (selWifEng) {
      selWifEng.addEventListener("change", (e) => {
        state.whatIfEnglishTier = Number(e.target.value);
        recomputeWhatIf();
        renderApp();
      });
    }

    const inpWifExp = document.getElementById("inp-whatif-exp");
    if (inpWifExp) {
      inpWifExp.addEventListener("input", (e) => {
        state.whatIfInternMonths = Number(e.target.value);
        document.getElementById("whatif-exp-value").textContent = `${e.target.value} tháng`;
      });
      inpWifExp.addEventListener("change", () => { recomputeWhatIf(); renderApp(); });
    }

    const btnResetWif = document.getElementById("btn-reset-whatif");
    if (btnResetWif) {
      btnResetWif.addEventListener("click", () => {
        state.whatIfAddedSkillIds = new Set();
        state.whatIfEnglishTier = null;
        state.whatIfInternMonths = null;
        recomputeWhatIf();
        renderApp();
      });
    }
  }

  document.addEventListener("DOMContentLoaded", checkBackendAndInit);
})();
