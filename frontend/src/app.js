/**
 * HUST CareerDSS v2.0 — Giao diện Apple Bento (6 Màn hình)
 * - Thiết kế đồng bộ từ Stitch UI Design System Template (Light Mode & Dark Mode)
 * - 100% logic tính toán thật (AHP 4x4, TOPSIS, SAW, What-If) & kết nối SQLite API
 */

(function () {
  const API_BASE = "/api";
  const LOCAL_PROFILES_KEY = "hust_career_dss_custom_profiles_v2";
  const THEME_STORAGE_KEY = "hust_career_dss_ios_theme";

  const AHP_RATIOS = [9, 8, 7, 6, 5, 4, 3.5, 3, 2.5, 2, 1.5, 4 / 3];

  const ENGLISH_TIERS = [
    { tier: 1, short: "Bậc 1 (A1)", label: "Bậc 1 — A1 (Cơ bản)" },
    { tier: 2, short: "Bậc 2 (A2)", label: "Bậc 2 — A2 (TOEIC ~400)" },
    { tier: 3, short: "Bậc 3 (B1)", label: "Bậc 3 — B1 (TOEIC 500–600 / Chuẩn đầu ra)" },
    { tier: 4, short: "Bậc 4 (B2)", label: "Bậc 4 — B2 (TOEIC 650–780 / IELTS 6.0–6.5)" },
    { tier: 5, short: "Bậc 5 (C1)", label: "Bậc 5 — C1 (TOEIC 800+ / IELTS 7.0+)" },
    { tier: 6, short: "Bậc 6 (C2)", label: "Bậc 6 — C2 (IELTS 8.0+ / Thành thạo)" },
  ];

  const ALL_LEVELS = ["Intern", "Fresher", "Junior", "Management Trainee"];

  const WORK_MODE_LABELS = {
    Any: "Tất cả",
    Onsite: "Onsite",
    Hybrid: "Hybrid",
    Remote: "Remote",
  };

  const PAGE_HASH = {
    overview: "#/tong-quan",
    profile: "#/ho-so",
    ahp: "#/trong-so",
    jobs: "#/goi-y",
    whatif: "#/what-if",
    math: "#/toan-hoc",
  };

  const HASH_TO_PAGE = {
    "#/tong-quan": "overview",
    "#/ho-so": "profile",
    "#/ho-so/moi": "profile",
    "#/trong-so": "ahp",
    "#/goi-y": "jobs",
    "#/what-if": "whatif",
    "#/toan-hoc": "math",
  };

  const CRIT_META = {
    C1: { fill: "fill-crimson", txt: "txt-crimson", hexLight: "#C81E2B", hexDark: "#FF5C67", short: "Kỹ năng" },
    C2: { fill: "fill-green", txt: "txt-green", hexLight: "#1B6B2E", hexDark: "#38D36D", short: "Lương" },
    C3: { fill: "fill-blue", txt: "txt-blue", hexLight: "#0055B8", hexDark: "#58A6FF", short: "Đi lại" },
    C4: { fill: "fill-amber", txt: "txt-amber", hexLight: "#B25000", hexDark: "#FFB340", short: "Hồ sơ" },
  };

  // Crisp inline SVG icons (Apple / Material Outlined style — works 100% offline)
  const ICONS = {
    grid: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.8"/><rect x="14" y="3" width="7" height="7" rx="1.8"/><rect x="3" y="14" width="7" height="7" rx="1.8"/><rect x="14" y="14" width="7" height="7" rx="1.8"/></svg>',
    person: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4.5 20a7.5 7.5 0 0 1 15 0"/></svg>',
    tune: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="6" x2="20" y2="6"/><circle cx="9" cy="6" r="2" fill="currentColor"/><line x1="4" y1="12" x2="20" y2="12"/><circle cx="15" cy="12" r="2" fill="currentColor"/><line x1="4" y1="18" x2="20" y2="18"/><circle cx="10" cy="18" r="2" fill="currentColor"/></svg>',
    work: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="7" width="18" height="13" rx="2.5"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M3 12h18"/></svg>',
    science: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h6"/><path d="M10 3v6l-5.2 8.7A2 2 0 0 0 6.5 21h11a2 2 0 0 0 1.7-3.3L14 9V3"/><path d="M7.5 15h9"/></svg>',
    functions: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 5H7l6 7-6 7h11"/></svg>',
    add: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
    sun: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2.2M12 19.8V22M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2 12h2.2M19.8 12H22M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/></svg>',
    moon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg>',
    filter: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="4" y1="6" x2="20" y2="6"/><line x1="7" y1="12" x2="17" y2="12"/><line x1="10" y1="18" x2="14" y2="18"/></svg>',
    award: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="9" r="5"/><path d="M8.5 13.5 7 21l5-2.5L17 21l-1.5-7.5"/></svg>',
    block: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><line x1="5.7" y1="5.7" x2="18.3" y2="18.3"/></svg>',
    trending: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>',
    badge: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2.5"/><circle cx="9" cy="11" r="2"/><path d="M6.5 16a3 3 0 0 1 5 0"/><line x1="14" y1="10" x2="18" y2="10"/><line x1="14" y1="14" x2="18" y2="14"/></svg>',
    location: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 1 1 13 0c0 5.4-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.2"/></svg>',
    checklist: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m4 7 2 2 4-4"/><line x1="13" y1="7" x2="20" y2="7"/><path d="m4 17 2 2 4-4"/><line x1="13" y1="17" x2="20" y2="17"/></svg>',
    close: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg>',
    alert: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M10.3 3.9 2.6 17.3A2 2 0 0 0 4.3 20h15.4a2 2 0 0 0 1.7-2.7L13.7 3.9a2 2 0 0 0-3.4 0Z"/><line x1="12" y1="9" x2="12" y2="13"/><circle cx="12" cy="16.5" r="0.8" fill="currentColor"/></svg>',
    search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><line x1="20" y1="20" x2="16.5" y2="16.5"/></svg>',
    refresh: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><polyline points="3 3 3 8 8 8"/></svg>',
  };

  function icon(name, sizeClass = "ab-icon-md") {
    return `<span class="ab-icon ${sizeClass}" aria-hidden="true">${ICONS[name] || ""}</span>`;
  }

  const state = {
    theme: "light",
    apiConnected: false,
    snapshot: window.DSS_DB_SNAPSHOT || null,
    localCustomProfiles: [],
    activePage: "overview",
    isCreatingNew: false,
    saveStatusMessage: "",
    saveStatusTone: "green",
    nameValidationError: "",
    lastClearedSkillIds: null,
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
    openSheet: null, // "overview-profile" | "overview-job" | "rejected" | "job"
    closingSheet: false,
    sheetJobId: null,
    sheetOpener: null,
    savingProfile: false,
    activeSkillCategory: "ALL",
    skillSearchText: "",
    activeAhpPreset: "default_40_30_20_10",
    ahpMatrix: null,
    ahpNormOpen: false,
    dssResult: null,
    selectedJobId: null,
    overviewQuickWhatIf: false,
    overviewQuickPreview: null,
    overviewQuickSkills: [],
    whatIfAddedSkillIds: new Set(),
    whatIfEnglishTier: null,
    whatIfInternMonths: null,
    whatIfResult: null,
    mathExpandedCols: true,
    shellMounted: false,
    lastRenderedPage: null,
    lastRenderedSheetKey: null,
    pageEnterTimer: null,
  };

  function prefersReducedMotion() {
    return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  // =========================================================================
  // UTILITIES & VIETNAMESE FORMATTERS
  // =========================================================================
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

  function fmtVi(value, minFrac = 0, maxFrac = minFrac) {
    const n = Number(value);
    if (!Number.isFinite(n)) return "—";
    try {
      return new Intl.NumberFormat("vi-VN", {
        minimumFractionDigits: minFrac,
        maximumFractionDigits: maxFrac,
      }).format(n);
    } catch {
      return n.toFixed(maxFrac).replace(".", ",");
    }
  }

  function getEnglishShort(tier) {
    const item = ENGLISH_TIERS.find((e) => e.tier === Number(tier));
    return item ? item.short : `Bậc ${tier}`;
  }

  function getShortProfileLabel(profile, sampleIndexMap) {
    const cleanName = String(profile.full_name || "Sinh viên").split("(")[0].trim();
    const parts = cleanName.split(/\s+/).filter(Boolean);
    const shortName = parts.length >= 2 ? parts.slice(-2).join(" ") : cleanName;
    if (Number(profile.is_sample) === 1) {
      const idx = sampleIndexMap.get(profile._key) || profile.id || 1;
      return `Mẫu #${idx} · ${shortName}`;
    }
    return `[${profile.major_code}] ${shortName}`;
  }

  function getProfileBadgeText(stu) {
    if (state.isCreatingNew) return "Bản nháp mới";
    if (Number(stu.is_sample) === 1) {
      const samples = getAllAvailableProfiles().filter((p) => Number(p.is_sample) === 1);
      const idx = samples.findIndex((p) => p._key === state.selectedProfileKey);
      return `Mẫu #${idx >= 0 ? idx + 1 : 1}`;
    }
    return "Hồ sơ của bạn";
  }

  function syncUrlHash(page, replace = false) {
    let targetHash = PAGE_HASH[page] || "#/tong-quan";
    if (page === "profile" && state.isCreatingNew) targetHash = "#/ho-so/moi";
    if (location.hash === targetHash) return;
    try {
      if (replace) history.replaceState(null, "", targetHash);
      else history.pushState(null, "", targetHash);
    } catch {
      // Ignore history restrictions in sandboxed file:// contexts.
    }
  }

  function readPageFromHash() {
    const raw = (location.hash || "").toLowerCase();
    return HASH_TO_PAGE[raw] || null;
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
    } catch {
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
    } catch {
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
          _key: Number(p.is_sample) === 1 ? `sample:${p.id}` : `db:${p.id}`,
          _source: Number(p.is_sample) === 1 ? "sample" : "db",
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

    const hashPage = readPageFromHash();
    if (hashPage) state.activePage = hashPage;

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
        // Fallback silently to bundled snapshot.
      }
    }

    const profiles = getAllAvailableProfiles();
    const defaultProfile = profiles.find((p) => p._key === "sample:1") || profiles[0];
    if (!defaultProfile) {
      document.getElementById("dss-app-root").innerHTML = `
        <div class="boot-screen">
          <div class="boot-card">
            <div class="boot-mark">H</div>
            <h1 class="boot-title">Không tải được dữ liệu hồ sơ</h1>
            <p class="boot-subtitle">Hãy tải lại trang hoặc kiểm tra máy chủ cục bộ.</p>
            <button type="button" class="ab-btn ab-btn-crimson" style="margin-top:16px;" onclick="location.reload()">Tải lại trang</button>
          </div>
        </div>
      `;
      return;
    }

    applyProfileToState(defaultProfile, true);

    window.addEventListener("hashchange", () => {
      const next = readPageFromHash();
      if (next && next !== state.activePage) {
        syncFormInputsIntoState();
        state.activePage = next;
        window.scrollTo(0, 0);
        refreshDSS();
      }
    });
  }

  function applyProfileToState(prof, isInitial = false) {
    state.isCreatingNew = false;
    state.saveStatusMessage = "";
    state.nameValidationError = "";
    state.lastClearedSkillIds = null;
    state.overviewQuickWhatIf = false;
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
    syncUrlHash(state.activePage, isInitial);
    refreshDSS();
  }

  function openEmptyCreateProfileForm() {
    state.isCreatingNew = true;
    state.saveStatusMessage = "";
    state.nameValidationError = "";
    state.lastClearedSkillIds = null;
    state.overviewQuickWhatIf = false;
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
      province_code: "HN",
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

    syncUrlHash("profile");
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
      state.nameValidationError = "Vui lòng nhập Họ và tên sinh viên trước khi lưu hồ sơ.";
      renderApp();
      document.getElementById("inp-student-name")?.focus();
      return;
    }
    state.nameValidationError = "";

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
        state.saveStatusTone = "green";
        state.saveStatusMessage = copyingSample
          ? `Đã lưu hồ sơ bản sao "${savedStu.full_name}" vào SQLite.`
          : `Đã lưu hồ sơ "${savedStu.full_name}" vào SQLite.`;
      } else {
        const localId = state.student.local_id || `LP_${Date.now()}`;
        const record = { ...payloadToSave, local_id: localId, is_sample: 0, _source: "local" };
        const previousProfiles = state.localCustomProfiles;
        state.localCustomProfiles = [record, ...previousProfiles.filter((p) => p.local_id !== localId)];
        try {
          saveLocalProfiles();
        } catch {
          state.localCustomProfiles = previousProfiles;
          throw new Error("Trình duyệt không cho phép lưu hồ sơ cục bộ.");
        }
        state.student = clone(record);
        state.selectedProfileKey = `local:${localId}`;
        state.saveStatusTone = "green";
        state.saveStatusMessage = `Đã lưu hồ sơ "${record.full_name}" trong trình duyệt này.`;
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
          state.saveStatusMessage += " Đã ghi nhận phiên tư vấn.";
        } catch {
          state.saveStatusTone = "amber";
          state.saveStatusMessage += " Chưa ghi được phiên tư vấn vào lịch sử.";
        }
      } else if (state.apiConnected && !state.dssResult.ahp.is_consistent) {
        state.saveStatusTone = "amber";
        state.saveStatusMessage += " CR đang ≥ 10%, hãy cân chỉnh trọng số AHP trước khi xem gợi ý.";
      }
      state.activePage = "ahp";
      syncUrlHash("ahp", true);
      window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? "auto" : "smooth" });
    } catch (error) {
      state.saveStatusTone = "crimson";
      state.saveStatusMessage = error.message || "Không thể lưu hồ sơ.";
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

  function getDisplayStudentName(fullName) {
    const raw = String(fullName || "Sinh viên").trim();
    const clean = raw.split("(")[0].trim();
    return clean || raw;
  }

  function findBestQuickWhatIfBundle(baseRes, basePayload) {
    const roadmap = baseRes.skill_gap_roadmap || [];
    if (roadmap.length === 0) return { skills: [], preview: null };

    // Collect candidate skill bundles from jobs rejected ONLY due to missing_mandatory_skills (1..3 missing skills)
    const studentSkillSet = new Set((baseRes.student.skill_ids || []).map(Number));
    const rejectedOnlySkillJobs = (baseRes.filter_report.rejected_jobs_sample || [])
      .filter((rj) => rj.reason_codes.length === 1 && rj.reason_codes[0] === "missing_mandatory_skills")
      .map((rj) => state.snapshot.jobs.find((j) => j.id === rj.job_id))
      .filter(Boolean);

    const bundleCounts = new Map();
    for (const job of rejectedOnlySkillJobs) {
      const missingMand = (job.required_skills || [])
        .filter((js) => Number(js.is_mandatory) === 1 && !studentSkillSet.has(Number(js.skill_id)))
        .map((js) => ({ skill_id: Number(js.skill_id), skill_name: js.skill_name }));
      if (missingMand.length > 0 && missingMand.length <= 3) {
        missingMand.sort((a, b) => a.skill_id - b.skill_id);
        const key = missingMand.map((s) => s.skill_id).join(",");
        const entry = bundleCounts.get(key) || { skills: missingMand, hits: 0 };
        entry.hits += 1;
        bundleCounts.set(key, entry);
      }
    }

    // Evaluate top candidate bundles (plus roadmap top-3 fallback) using the real engine
    const candidates = [...bundleCounts.values()]
      .sort((a, b) => b.hits - a.hits)
      .slice(0, 6)
      .map((b) => b.skills);
    candidates.push(roadmap.slice(0, 3).map((s) => ({ skill_id: Number(s.skill_id), skill_name: s.skill_name })));

    let bestSkills = candidates[candidates.length - 1];
    let bestPreview = null;
    for (const candSkills of candidates) {
      const ids = candSkills.map((s) => s.skill_id);
      const preview = window.DSSClientEngine.runWhatIfLocal(state.snapshot, {
        ...basePayload,
        added_skill_ids: ids,
      });
      if (
        !bestPreview ||
        preview.newly_eligible_count > bestPreview.newly_eligible_count ||
        (preview.newly_eligible_count === bestPreview.newly_eligible_count && candSkills.length < bestSkills.length)
      ) {
        bestPreview = preview;
        bestSkills = candSkills;
      }
    }

    return { skills: bestSkills, preview: bestPreview };
  }

  function recomputeDSS() {
    const payload = decisionPayload();
    state.dssResult = window.DSSClientEngine.runPipelineLocal(state.snapshot, payload, true);

    const ranked = state.dssResult.ranked_jobs;
    if (!ranked.some((job) => job.id === state.selectedJobId)) {
      state.selectedJobId = ranked[0]?.id ?? null;
    }

    // Compute highest-impact Quick What-If bundle (up to 3 skills) for Overview card
    const quick = findBestQuickWhatIfBundle(state.dssResult, payload);
    state.overviewQuickSkills = quick.skills;
    state.overviewQuickPreview = quick.preview;

    recomputeWhatIf();
  }

  function refreshDSS() {
    recomputeDSS();
    renderApp();
  }

  function recomputeWhatIf() {
    const selected = new Set((state.student.skill_ids || []).map(Number));
    const roadmapIds = new Set((state.dssResult.skill_gap_roadmap || []).map((skill) => Number(skill.skill_id)));
    state.whatIfAddedSkillIds = new Set(
      [...state.whatIfAddedSkillIds].filter((id) => roadmapIds.has(id) && !selected.has(id))
    );
    state.whatIfResult = window.DSSClientEngine.runWhatIfLocal(state.snapshot, {
      ...decisionPayload(),
      added_skill_ids: Array.from(state.whatIfAddedSkillIds),
      simulated_english_tier: state.whatIfEnglishTier ?? state.student.english_tier,
      simulated_internship_months: state.whatIfInternMonths ?? state.student.internship_months,
    });
  }

  function navigateToPage(page) {
    syncFormInputsIntoState();
    state.activePage = page;
    syncUrlHash(page);
    window.scrollTo(0, 0);
    refreshDSS();
  }

  // =========================================================================
  // SVG VISUALS: CONCENTRIC ACTIVITY RINGS, SPARKLINE, RADAR
  // =========================================================================
  function buildOverviewRingsSVG(jobRatio, gpaRatio, skillRatio) {
    const rings = [
      { r: 42, ratio: Math.min(1, Math.max(0, jobRatio)), color: "var(--crimson)" },
      { r: 31, ratio: Math.min(1, Math.max(0, gpaRatio)), color: "var(--green-ring)" },
      { r: 20, ratio: Math.min(1, Math.max(0, skillRatio)), color: "var(--blue-ring)" },
    ];
    return `
      <div class="ov-rings-box" aria-hidden="true">
        <svg viewBox="0 0 100 100" class="ov-rings-svg">
          ${rings
            .map((rg) => {
              const circ = 2 * Math.PI * rg.r;
              const offset = circ * (1 - rg.ratio);
              return `
                <circle cx="50" cy="50" r="${rg.r}" fill="none" stroke="var(--ring-track)" stroke-width="8" />
                ${
                  rg.ratio > 0
                    ? `<circle cx="50" cy="50" r="${rg.r}" fill="none" stroke="${rg.color}" stroke-width="8" stroke-linecap="round" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}" />`
                    : ""
                }
              `;
            })
            .join("")}
        </svg>
      </div>
    `;
  }

  function buildSparklineSVG(baselineCount, simulatedCount, totalJobs) {
    const maxRef = Math.max(1, totalJobs * 0.45, simulatedCount, baselineCount);
    const yEnd = Math.max(6, Math.min(40, 42 - (Math.max(baselineCount, simulatedCount) / maxRef) * 34));
    const yMid = Math.max(12, Math.min(42, 42 - (baselineCount / maxRef) * 28));
    const yStart = Math.min(42, yMid + 10);
    return `
      <div class="ov-spark-wrap">
        <svg viewBox="0 0 240 48" width="100%" height="100%" style="overflow:visible;" aria-hidden="true">
          <defs>
            <linearGradient id="abSparkGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="var(--green-ring)" stop-opacity="0.20" />
              <stop offset="100%" stop-color="var(--green-ring)" stop-opacity="0" />
            </linearGradient>
          </defs>
          <path d="M0 ${yStart.toFixed(1)} C45 ${(yStart - 3).toFixed(1)}, 80 ${(yMid + 2).toFixed(1)}, 125 ${yMid.toFixed(1)} C165 ${(yMid - 4).toFixed(1)}, 205 ${(yEnd + 3).toFixed(1)}, 240 ${yEnd.toFixed(1)} L240 48 L0 48 Z" fill="url(#abSparkGrad)" />
          <path d="M0 ${yStart.toFixed(1)} C45 ${(yStart - 3).toFixed(1)}, 80 ${(yMid + 2).toFixed(1)}, 125 ${yMid.toFixed(1)} C165 ${(yMid - 4).toFixed(1)}, 205 ${(yEnd + 3).toFixed(1)}, 240 ${yEnd.toFixed(1)}" fill="none" stroke="var(--green-ring)" stroke-width="2.5" stroke-linecap="round" />
          <circle cx="240" cy="${yEnd.toFixed(1)}" r="4" fill="var(--green-ring)" />
        </svg>
      </div>
    `;
  }

  function buildRadar4ChartSVG(selectedJob, top1Job) {
    if (!selectedJob) return "";
    const width = 340;
    const height = 240;
    const cx = width / 2;
    const cy = height / 2 + 2;
    const radius = 82;
    const isDark = state.theme === "dark";
    const axesMeta = [
      { label: "C1 Kỹ năng", color: isDark ? CRIT_META.C1.hexDark : CRIT_META.C1.hexLight },
      { label: "C2 Lương", color: isDark ? CRIT_META.C2.hexDark : CRIT_META.C2.hexLight },
      { label: "C3 Đi lại", color: isDark ? CRIT_META.C3.hexDark : CRIT_META.C3.hexLight },
      { label: "C4 Hồ sơ", color: isDark ? CRIT_META.C4.hexDark : CRIT_META.C4.hexLight },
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
    const selStroke = axesMeta[0].color;
    const topStroke = axesMeta[1].color;

    function getPt(idx, ratio) {
      const angle = (Math.PI * 2 * idx) / 4 - Math.PI / 2;
      return [cx + radius * ratio * Math.cos(angle), cy + radius * ratio * Math.sin(angle)];
    }

    let grids = "";
    [0.33, 0.66, 1.0].forEach((lv) => {
      const pts = [0, 1, 2, 3].map((i) => getPt(i, lv).map((n) => n.toFixed(1)).join(",")).join(" ");
      grids += `<polygon points="${pts}" fill="none" stroke="var(--radar-grid)" stroke-width="1" stroke-dasharray="${lv === 1.0 ? "none" : "3,3"}" />`;
    });

    let axes = "";
    let lbls = "";
    const anchors = ["middle", "start", "middle", "end"];
    const offsets = [[0, -13], [10, 0], [0, 15], [-10, 0]];
    for (let i = 0; i < 4; i++) {
      const [ex, ey] = getPt(i, 1.0);
      axes += `<line x1="${cx}" y1="${cy}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="var(--radar-grid)" stroke-width="1" />`;
      const [lx, ly] = getPt(i, 1.08);
      lbls += `<text x="${(lx + offsets[i][0]).toFixed(1)}" y="${(ly + offsets[i][1]).toFixed(1)}" text-anchor="${anchors[i]}" dominant-baseline="middle" font-size="11" font-weight="700" fill="${axesMeta[i].color}">${axesMeta[i].label}</text>`;
    }

    const topPoly = [0, 1, 2, 3].map((i) => getPt(i, topVals[i]).map((n) => n.toFixed(1)).join(",")).join(" ");
    const selPts = [0, 1, 2, 3].map((i) => getPt(i, selVals[i]));
    const selPoly = selPts.map((p) => p.map((n) => n.toFixed(1)).join(",")).join(" ");
    const dots = selPts
      .map((p, i) => `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="4" fill="${axesMeta[i].color}" stroke="var(--bg-card)" stroke-width="1.5" />`)
      .join("");

    return `
      <div class="ab-radar-box">
        <svg viewBox="0 0 ${width} ${height}" width="100%" height="225" role="img" aria-label="Biểu đồ Radar so sánh 4 tiêu chí">
          ${grids}
          ${axes}
          <polygon points="${topPoly}" fill="${isDark ? "rgba(56,211,109,0.12)" : "rgba(27,107,46,0.10)"}" stroke="${topStroke}" stroke-width="1.8" stroke-dasharray="4,3" />
          <polygon points="${selPoly}" fill="${isDark ? "rgba(255,92,103,0.20)" : "rgba(200,30,43,0.16)"}" stroke="${selStroke}" stroke-width="2.4" />
          ${dots}
          ${lbls}
        </svg>
        <div class="ab-radar-legend">
          <span><strong class="txt-crimson">●</strong> Đang xem (#${selectedJob.topsis.rank})</span>
          <span><strong class="txt-green">◌</strong> Dẫn đầu (#1 ${top1Job ? escapeHtml(top1Job.company_short) : ""})</span>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // SCREEN 1: TỔNG QUAN (APPLE BENTO — STITCH 01_overview.html)
  // =========================================================================
  function getRejectionGroups(fr) {
    const rc = fr.reason_counts || {};
    const radius = (rc.over_50km_not_remote || 0) + (rc.exceeds_user_radius || 0);
    const salary = rc.below_min_salary || 0;
    const skills = rc.missing_mandatory_skills || 0;
    const other =
      (rc.below_min_gpa || 0) +
      (rc.below_min_english || 0) +
      (rc.below_min_experience || 0) +
      (rc.work_mode_mismatch || 0) +
      (rc.level_mismatch || 0);
    const sum = Math.max(1, radius + salary + skills + other);
    return {
      items: [
        { key: "radius", label: "Bán kính", count: radius, pct: (radius / sum) * 100, dot: "dot-blue", fill: "fill-blue" },
        { key: "salary", label: "Lương", count: salary, pct: (salary / sum) * 100, dot: "dot-amber", fill: "fill-amber" },
        { key: "skills", label: "Kỹ năng", count: skills, pct: (skills / sum) * 100, dot: "dot-crimson", fill: "fill-crimson" },
        { key: "other", label: "GPA/KN", count: other, pct: (other / sum) * 100, dot: "dot-muted", fill: "fill-muted" },
      ],
    };
  }

  function renderOverviewPage() {
    const res = state.dssResult;
    const stu = res.student;
    const fr = res.filter_report;
    const ahp = res.ahp;
    const totalSkills = (state.snapshot.skills || []).length;
    const skillCount = (stu.skill_ids || []).length;
    const quickWif = state.overviewQuickPreview || {
      baseline_eligible_count: fr.eligible_count,
      simulated_eligible_count: fr.eligible_count,
      newly_eligible_count: 0,
    };
    const top3Skills = (res.skill_gap_roadmap || []).slice(0, 3);
    const quickSkills = state.overviewQuickSkills && state.overviewQuickSkills.length > 0 ? state.overviewQuickSkills : top3Skills;
    const activeQuick = state.overviewQuickWhatIf && quickSkills.length > 0 && ahp.is_consistent;
    const displayJobsCount = activeQuick ? quickWif.simulated_eligible_count : fr.eligible_count;
    const top3Jobs = ahp.is_consistent ? (res.ranked_jobs || []).slice(0, 3) : [];
    const rejGroups = getRejectionGroups(fr);
    const jobsLabel = fr.allow_soft_mismatch
      ? "Tin đang xét"
      : activeQuick
      ? "Tin (What-If)"
      : "Tin đạt";

    const maxSkillImpact = Math.max(
      1,
      ...top3Skills.map((sk) => (sk.unlocks_mandatory_jobs || 0) + (sk.boosts_optional_jobs || 0))
    );

    const metaParts = [];
    if (stu.student_code) metaParts.push(`MSSV ${stu.student_code}`);
    if (stu.full_address) metaParts.push(stu.full_address);

    return `
      <div class="ab-page-head">
        <h1 class="ab-page-title">Tổng quan</h1>
        <span class="ab-status-pill" title="${state.apiConnected ? "Đang kết nối máy chủ SQLite cục bộ" : "Đang dùng dữ liệu tích hợp trên trình duyệt"}">
          <span class="ab-dot ${state.apiConnected ? "dot-green" : "dot-amber"}" aria-hidden="true"></span>
          <span>${state.apiConnected ? "SQLite" : "Trình duyệt"}</span>
        </span>
      </div>

      <div class="ab-grid ab-grid-overview">
        <!-- PRIORITY 1: Hồ sơ sinh viên + Tên ngành + GPA + Activity Rings (7 cols) -->
        <button id="card-overview-profile" type="button" class="ab-card ab-card-hero ab-card-interactive ov-profile-card md-span-6 lg-span-7 ab-stagger" style="--stagger-i:0;">
          <div class="ab-card-head" style="width:100%;">
            <div class="ab-card-title-group">
              <span class="ab-card-icon icon-crimson">${icon("person")}</span>
              <span class="ab-card-title">Hồ sơ sinh viên</span>
            </div>
            <div style="display:flex; align-items:center; gap:8px;">
              <span class="ab-pill ${Number(stu.is_sample) === 1 ? "pill-crimson-solid" : "pill-green-soft"}">
                ${escapeHtml(getProfileBadgeText(stu))}
              </span>
              <span class="ab-pill pill-neutral">Chi tiết →</span>
            </div>
          </div>

          <div class="ov-profile-body" style="width:100%;">
            <div style="flex:1; min-width:0;">
              <div class="ov-student-name">${escapeHtml(getDisplayStudentName(stu.full_name))}</div>
              <div class="ov-student-major">${escapeHtml(stu.major_code)} · ${escapeHtml(stu.major_name || "Chưa chọn ngành")}</div>
              <div class="ov-student-meta">${escapeHtml(metaParts.join(" · "))}</div>

              <div class="ov-mini-stats">
                <div class="ov-mini-stat">
                  <div class="ov-mini-stat-label">GPA (thang 4)</div>
                  <div class="ov-mini-stat-val txt-green">${fmtVi(stu.gpa, 2)}</div>
                </div>
                <div class="ov-mini-stat">
                  <div class="ov-mini-stat-label">Kỹ năng</div>
                  <div class="ov-mini-stat-val txt-ink">${skillCount}/${totalSkills}</div>
                </div>
                <div class="ov-mini-stat">
                  <div class="ov-mini-stat-label">${jobsLabel}</div>
                  <div class="ov-mini-stat-val ${activeQuick ? "txt-green" : "txt-crimson"}">${displayJobsCount}/${fr.total_jobs}</div>
                </div>
              </div>
            </div>

            ${buildOverviewRingsSVG(
              displayJobsCount / Math.max(1, fr.total_jobs),
              Number(stu.gpa) / 4.0,
              skillCount / Math.max(1, totalSkills)
            )}
          </div>
        </button>

        <!-- PRIORITY 2: Điều kiện lọc (5 cols) -->
        <button type="button" class="ab-card ab-card-hero ab-card-interactive ov-cond-card md-span-6 lg-span-5 btn-goto-page ab-stagger" style="--stagger-i:1;" data-page="profile">
          <div class="ab-card-head" style="width:100%;">
            <div class="ab-card-title-group">
              <span class="ab-card-icon icon-blue">${icon("filter")}</span>
              <span class="ab-card-title">Điều kiện lọc</span>
            </div>
            <span class="ab-pill pill-ink">Hình thức: ${escapeHtml(WORK_MODE_LABELS[fr.preferred_work_mode] || fr.preferred_work_mode)}</span>
          </div>

          <div class="ov-cond-grid" style="width:100%;">
            <div class="ov-cond-tile">
              <div class="ov-cond-label">Lương sàn</div>
              <div class="ov-cond-val">≥ ${fmtVi(fr.min_expected_salary, 1)} tr</div>
            </div>
            <div class="ov-cond-tile">
              <div class="ov-cond-label">Bán kính</div>
              <div class="ov-cond-val">≤ ${fmtVi(fr.max_radius_km, 0, 1)} km</div>
            </div>
            <div class="ov-cond-tile">
              <div class="ov-cond-label">Ngoại ngữ</div>
              <div class="ov-cond-val">${escapeHtml(getEnglishShort(stu.english_tier))}</div>
            </div>
            <div class="ov-cond-tile">
              <div class="ov-cond-label">Thực tập</div>
              <div class="ov-cond-val">${stu.internship_months} tháng</div>
            </div>
          </div>
        </button>

        <!-- PRIORITY 3: Top 3 gợi ý phù hợp nhất (12 cols) -->
        <section class="ab-card ab-card-hero ov-top3-card md-span-6 lg-span-12 ab-stagger" style="--stagger-i:2;">
          <div class="ab-card-head">
            <div class="ab-card-title-group">
              <span class="ab-card-icon icon-crimson">${icon("award")}</span>
              <span class="ab-card-title ab-card-title-lg">Top 3 gợi ý phù hợp nhất</span>
              ${fr.allow_soft_mismatch ? '<span class="ab-pill ab-pill-xs pill-amber-soft">Xem mở rộng</span>' : ""}
            </div>
            <button type="button" class="ab-btn ab-btn-crimson ab-btn-sm btn-goto-page" data-page="jobs" ${ahp.is_consistent ? "" : "disabled"}>
              Xem tất cả ${fr.eligible_count} →
            </button>
          </div>

          ${
            !ahp.is_consistent
              ? renderAhpInlineAlert()
              : top3Jobs.length === 0
              ? `
                <div class="ab-subcard ab-empty-card">
                  <div style="font-weight:700; font-size:15px;">Hiện có 0 việc làm thỏa mãn đồng thời mọi điều kiện lọc</div>
                  <p class="ab-page-sub" style="max-width:540px;">Bạn có thể tích thêm kỹ năng đang có, mở rộng bán kính hoặc thử mô phỏng trong Phòng Lab What-If.</p>
                  <div class="ab-page-actions" style="margin-top:6px;">
                    <button type="button" class="ab-btn ab-btn-crimson ab-btn-sm btn-goto-page" data-page="profile">Chỉnh Hồ sơ &amp; Kỹ năng</button>
                    <button type="button" class="ab-btn ab-btn-surface ab-btn-sm btn-goto-page" data-page="whatif">Mở Phòng Lab What-If</button>
                  </div>
                </div>
              `
              : `
                <div class="ov-top3-grid">
                  ${top3Jobs
                    .map((job) => {
                      const rk = job.topsis.rank;
                      const cv = job.evaluation.criteria_values;
                      const dist = job.evaluation.distance_info;
                      const isRemote = job.work_mode === "Remote";
                      const distColor = isRemote ? "txt-green" : cv.C3 <= 12 ? "txt-amber" : "txt-blue";
                      const distDot = isRemote ? "dot-green" : cv.C3 <= 12 ? "dot-amber" : "dot-blue";
                      const distText = isRemote ? "Remote" : `${fmtVi(dist.office_distance_km_display, 1, 2)} km`;
                      return `
                        <button type="button" class="ov-job-tile ${rk === 1 ? "rank-1" : ""} btn-overview-job" data-job-id="${job.id}">
                          <div class="ov-job-tile-top">
                            <span class="ab-pill ${rk === 1 ? "pill-crimson-solid" : "pill-white"} mono">#${rk} TOPSIS</span>
                            <span class="mono ${rk === 1 ? "txt-crimson" : "txt-ink"}" style="font-size:15px; font-weight:700;">C* ${fmtVi(job.topsis.c_star, 4)}</span>
                          </div>
                          <div>
                            <div class="ov-job-tile-title">${escapeHtml(job.title)}</div>
                            <div class="ov-job-tile-org">${escapeHtml(job.company_short)} · ${escapeHtml(job.office_name)}</div>
                            ${job.soft_warnings && job.soft_warnings.length ? '<span class="ab-pill ab-pill-xs pill-amber-soft" style="margin-top:6px;">Thiếu yêu cầu tuyển dụng</span>' : ""}
                          </div>
                          <div class="ov-job-tile-foot mono">
                            <span class="txt-ink" style="font-weight:700;">${fmtVi(cv.C2, 2)} tr</span>
                            <span class="txt-ink" style="font-size:12px; font-weight:600;">Kỹ năng ${fmtVi(cv.C1, 1)}%</span>
                            <span class="${distColor}" style="display:inline-flex; align-items:center; gap:5px; font-family:var(--font-sans); font-size:12px; font-weight:600;">
                              <span class="ab-dot ${distDot}"></span>${distText}
                            </span>
                          </div>
                        </button>
                      `;
                    })
                    .join("")}
                </div>
              `
          }
        </section>

        <!-- SECONDARY ZONE DIVIDER -->
        <div class="ov-sec-divider md-span-6 lg-span-12">
          <div class="ab-section-kicker">Phân tích &amp; Công cụ bổ sung</div>
        </div>

        <!-- SECONDARY 1: Tin phù hợp + Sparkline (4 cols) -->
        <div class="ab-card ab-card-quiet ov-sec-card md-span-3 lg-span-4 ab-stagger" style="--stagger-i:3;">
          <div class="ab-card-head">
            <div class="ab-card-title-group" style="gap:7px;">
              <span class="txt-green">${icon("work", "ab-icon-sm")}</span>
              <span class="ab-section-kicker">${fr.allow_soft_mismatch ? "Tin đang xét" : "Tin phù hợp"}</span>
            </div>
            ${
              quickWif.newly_eligible_count > 0
                ? `<span class="ab-pill ab-pill-xs pill-green-soft mono">+${quickWif.newly_eligible_count} What-If</span>`
                : `<span class="ab-pill ab-pill-xs pill-neutral mono">Ổn định</span>`
            }
          </div>

          <div class="ov-big-metric">
            <span class="ov-big-num ${activeQuick ? "txt-green" : "txt-ink"}">${displayJobsCount}</span>
            <span class="mono txt-muted" style="font-size:12.5px;">/ ${fr.total_jobs}</span>
          </div>

          ${buildSparklineSVG(fr.eligible_count, quickWif.simulated_eligible_count, fr.total_jobs)}
        </div>

        <!-- SECONDARY 2: Trọng số AHP + CR (4 cols) -->
        <button type="button" class="ab-card ab-card-quiet ab-card-interactive ov-sec-card md-span-3 lg-span-4 btn-goto-page ab-stagger" style="--stagger-i:4;" data-page="ahp">
          <div class="ab-card-head" style="width:100%;">
            <div class="ab-card-title-group" style="gap:7px;">
              <span class="txt-blue">${icon("tune", "ab-icon-sm")}</span>
              <span class="ab-section-kicker">Trọng số AHP</span>
            </div>
            <span class="ab-pill ab-pill-xs ${ahp.is_consistent ? "pill-green-soft" : "pill-crimson-soft"} mono">
              CR ${fmtVi(ahp.cr * 100, 1)}%
            </span>
          </div>

          <div class="ab-bar-list" style="width:100%;">
            ${res.criteria
              .map((c, idx) => {
                const m = CRIT_META[c.code];
                const pct = Math.round(ahp.weights[idx] * 100);
                return `
                  <div class="ab-bar-row">
                    <span class="ab-bar-label">${escapeHtml(m.short)}</span>
                    <div class="ab-bar-track">
                      <div class="ab-bar-fill ${m.fill}" style="width:${(ahp.weights[idx] * 100).toFixed(1)}%;"></div>
                    </div>
                    <span class="ab-bar-val">${pct}%</span>
                  </div>
                `;
              })
              .join("")}
          </div>
        </button>

        <!-- SECONDARY 3: Thử What-If nhanh (4 cols) -->
        <section class="ab-card ab-card-quiet ov-sec-card md-span-6 lg-span-4 ab-stagger" style="--stagger-i:5;">
          <div class="ab-card-head">
            <div class="ab-card-title-group" style="gap:7px;">
              <span class="txt-green">${icon("science", "ab-icon-sm")}</span>
              <span class="ab-section-kicker">Thử What-If</span>
            </div>
            <button
              id="ov-whatif-toggle"
              type="button"
              role="switch"
              aria-checked="${activeQuick}"
              aria-label="Bật xem trước mô phỏng What-If với bộ kỹ năng gợi ý"
              class="ab-switch"
              ${quickSkills.length === 0 || !ahp.is_consistent ? "disabled" : ""}
            >
              <span class="ab-switch-knob"></span>
            </button>
          </div>

          <div class="ov-big-metric">
            <span class="mono" style="font-size:24px; font-weight:700; letter-spacing:-0.02em;">
              ${fr.eligible_count} → ${quickWif.simulated_eligible_count}
            </span>
            <span class="ab-pill ab-pill-xs ${quickWif.newly_eligible_count > 0 ? "pill-green-soft" : "pill-neutral"} mono">
              ${quickWif.newly_eligible_count > 0 ? `+${quickWif.newly_eligible_count} tin` : "0 tin mới"}
            </span>
          </div>

          <div class="ab-chip-row">
            ${
              quickSkills.length > 0
                ? quickSkills.map((sk) => `<span class="ab-chip-static">+ ${escapeHtml(sk.skill_name)}</span>`).join("")
                : `<span class="ab-page-sub">Chưa có kỹ năng thiếu trong phạm vi lọc</span>`
            }
          </div>
        </section>

        <!-- SECONDARY 4: Tin bị loại Breakdown (6 cols) -->
        <button id="card-overview-rejected" type="button" class="ab-card ab-card-quiet ab-card-interactive ov-sec-card md-span-3 lg-span-6 ab-stagger" style="--stagger-i:6;">
          <div class="ab-card-head" style="width:100%;">
            <div class="ab-card-title-group" style="gap:7px;">
              <span class="txt-amber">${icon("block", "ab-icon-sm")}</span>
              <span class="ab-section-kicker">Tin bị loại</span>
            </div>
            <span class="ab-pill ab-pill-xs pill-ink mono">${fr.rejected_count} / ${fr.total_jobs}</span>
          </div>

          <div class="ov-rej-bar" aria-hidden="true">
            ${
              fr.rejected_count > 0
                ? rejGroups.items
                    .filter((it) => it.count > 0)
                    .map((it) => `<div class="${it.fill}" style="width:${it.pct.toFixed(1)}%;" title="${it.label}: ${it.count} lượt"></div>`)
                    .join("")
                : `<div class="fill-green" style="width:100%;"></div>`
            }
          </div>

          <div class="ov-rej-legend" style="width:100%;">
            ${rejGroups.items
              .map(
                (it) => `
                <div class="ov-rej-legend-item">
                  <span class="ov-rej-legend-name"><span class="ab-dot ${it.dot}"></span>${it.label}</span>
                  <span class="mono" style="font-weight:600;">${it.count}</span>
                </div>
              `
              )
              .join("")}
          </div>
        </button>

        <!-- SECONDARY 5: Top 3 Kỹ năng gợi ý (6 cols) -->
        <button type="button" class="ab-card ab-card-quiet ab-card-interactive ov-sec-card md-span-3 lg-span-6 btn-goto-page ab-stagger" style="--stagger-i:7;" data-page="whatif">
          <div class="ab-card-head" style="width:100%;">
            <div class="ab-card-title-group" style="gap:7px;">
              <span class="txt-blue">${icon("trending", "ab-icon-sm")}</span>
              <span class="ab-section-kicker">Kỹ năng gợi ý</span>
            </div>
            <span class="ab-pill ab-pill-xs pill-blue-soft">Top ${top3Skills.length || 0}</span>
          </div>

          ${
            top3Skills.length === 0
              ? `<p class="ab-page-sub">Hồ sơ đã bao phủ tốt các kỹ năng trong bán kính lọc hiện tại.</p>`
              : `
                <div class="ab-bar-list" style="width:100%;">
                  ${top3Skills
                    .map((sk) => {
                      const totalMentions = (sk.unlocks_mandatory_jobs || 0) + (sk.boosts_optional_jobs || 0);
                      const widthPct = Math.max(18, Math.round((totalMentions / maxSkillImpact) * 100));
                      const countText =
                        sk.unlocks_mandatory_jobs > 0
                          ? `${sk.unlocks_mandatory_jobs} tin`
                          : `${sk.boosts_optional_jobs} ưu tiên`;
                      return `
                        <div class="ab-bar-row">
                          <span class="ab-bar-label ab-bar-label-wide truncate">${escapeHtml(sk.skill_name)}</span>
                          <div class="ab-bar-track">
                            <div class="ab-bar-fill fill-blue" style="width:${widthPct}%;"></div>
                          </div>
                          <span class="ab-bar-val" style="width:62px;">${countText}</span>
                        </div>
                      `;
                    })
                    .join("")}
                </div>
              `
          }
        </button>
      </div>
    `;
  }

  // =========================================================================
  // SHARED ALERTS & SHEETS (MODALS)
  // =========================================================================
  function renderAhpInlineAlert() {
    const crPct = fmtVi(state.dssResult.ahp.cr * 100, 1);
    return `
      <div class="ahp-warning-box" role="status">
        <div style="display:flex; align-items:center; gap:8px; font-weight:700; color:var(--crimson);">
          ${icon("alert", "ab-icon-sm")}
          <span>Ma trận AHP đang mâu thuẫn (CR = ${crPct}% ≥ 10%)</span>
        </div>
        <p style="font-size:12.5px; color:var(--text-ink);">
          Kết quả xếp hạng tạm khóa cho đến khi chỉ số nhất quán CR giảm xuống dưới 10%.
        </p>
        <div>
          <button type="button" class="ab-btn ab-btn-crimson ab-btn-sm btn-goto-page" data-page="ahp">
            Cân chỉnh trọng số AHP →
          </button>
        </div>
      </div>
    `;
  }

  function renderAhpWarning(title = "Cần chỉnh trọng số AHP") {
    const crPct = fmtVi(state.dssResult.ahp.cr * 100, 1);
    return `
      <div class="ab-page-head">
        <h1 class="ab-page-title">${escapeHtml(title)}</h1>
        <span class="ab-pill pill-crimson-soft mono">CR = ${crPct}% · Mâu thuẫn</span>
      </div>
      <section class="ab-card ab-empty-card" role="status">
        <span class="ab-card-icon icon-crimson" style="width:44px; height:44px;">${icon("alert", "ab-icon-lg")}</span>
        <h2 style="font-size:17px; font-weight:700;">Ma trận trọng số đang mâu thuẫn (CR = ${crPct}%)</h2>
        <p class="ab-page-sub" style="max-width:520px;">
          Theo phương pháp Saaty, chỉ số nhất quán CR cần nhỏ hơn 10% trước khi tính điểm TOPSIS, SAW hoặc chạy mô phỏng What-If.
        </p>
        <button type="button" class="ab-btn ab-btn-crimson btn-goto-page" data-page="ahp" style="margin-top:6px;">
          Đi tới Trọng số AHP để sửa →
        </button>
      </section>
    `;
  }

  function renderDialog(title, subtitle, body, wide = false) {
    return `
      <dialog id="active-sheet" class="ab-dialog ${wide ? "ab-dialog-wide" : ""}" aria-labelledby="sheet-title">
        <div class="ab-dialog-inner">
          <div class="ab-dialog-head">
            <div>
              <h2 id="sheet-title" class="ab-dialog-title">${escapeHtml(title)}</h2>
              ${subtitle ? `<p class="ab-dialog-sub">${escapeHtml(subtitle)}</p>` : ""}
            </div>
            <button type="button" class="ab-dialog-close" data-sheet-close aria-label="Đóng" autofocus>
              ${icon("close", "ab-icon-sm")}
            </button>
          </div>
          <div class="ab-dialog-body">${body}</div>
        </div>
      </dialog>
    `;
  }

  function renderOverviewProfileModal() {
    const res = state.dssResult;
    const stu = res.student;
    const fr = res.filter_report;
    const totalSkills = (state.snapshot.skills || []).length;
    const skillCount = (stu.skill_ids || []).length;
    return renderDialog(
      getDisplayStudentName(stu.full_name),
      getProfileBadgeText(stu),
      `
        <div class="ab-kv-list">
          <div class="ab-kv-row"><span class="ab-kv-key">Ngành đào tạo</span><span class="ab-kv-val">${escapeHtml(stu.major_code)} · ${escapeHtml(stu.major_name || "")}</span></div>
          ${stu.student_code ? `<div class="ab-kv-row"><span class="ab-kv-key">Mã sinh viên</span><span class="ab-kv-val mono">${escapeHtml(stu.student_code)}</span></div>` : ""}
          <div class="ab-kv-row"><span class="ab-kv-key">Địa chỉ xuất phát</span><span class="ab-kv-val">${escapeHtml(stu.full_address)}</span></div>
          <div class="ab-kv-row"><span class="ab-kv-key">GPA thang 4</span><span class="ab-kv-val mono txt-green">${fmtVi(stu.gpa, 2)} / 4,00</span></div>
          <div class="ab-kv-row"><span class="ab-kv-key">Ngoại ngữ</span><span class="ab-kv-val">${escapeHtml(getEnglishShort(stu.english_tier))}${stu.english_cert ? ` (${escapeHtml(stu.english_cert)})` : ""}</span></div>
          <div class="ab-kv-row"><span class="ab-kv-key">Kinh nghiệm thực tập</span><span class="ab-kv-val mono">${stu.internship_months} tháng</span></div>
          <div class="ab-kv-row"><span class="ab-kv-key">Kỹ năng đã tích</span><span class="ab-kv-val mono">${skillCount} / ${totalSkills}</span></div>
          <div class="ab-kv-row"><span class="ab-kv-key">${fr.allow_soft_mismatch ? "Tin đang xét" : "Tin đủ điều kiện"}</span><span class="ab-kv-val mono txt-crimson">${fr.eligible_count} / ${fr.total_jobs}</span></div>
        </div>
        <div class="ab-card-footer-btns">
          <button type="button" class="ab-btn ab-btn-crimson btn-modal-goto" data-page="profile">Chỉnh sửa hồ sơ →</button>
          <button type="button" class="ab-btn ab-btn-subtle btn-modal-goto" data-page="jobs" ${res.ahp.is_consistent ? "" : "disabled"}>Xem gợi ý việc làm</button>
        </div>
      `
    );
  }

  function renderOverviewJobModal(job) {
    const cv = job.evaluation.criteria_values;
    const dist = job.evaluation.distance_info;
    const sa = job.evaluation.skill_analysis;
    const c3Text =
      job.work_mode === "Remote"
        ? `0 km (Remote · VP cách ${fmtVi(dist.office_distance_km_display, 2)} km ước tính)`
        : `${fmtVi(dist.office_distance_km_display, 2)} km ước tính (${job.work_mode})`;
    return renderDialog(
      `#${job.topsis.rank} · ${job.title}`,
      `${job.job_code} · ${job.company_short} · ${job.office_name}`,
      `
        ${
          job.soft_warnings && job.soft_warnings.length
            ? `<div class="ab-banner ab-banner-amber" style="margin-bottom:0;"><span>Thiếu yêu cầu tuyển dụng: ${escapeHtml(job.soft_warnings.join("; "))}</span></div>`
            : ""
        }
        <div class="ab-kv-list">
          <div class="ab-kv-row"><span class="ab-kv-key">Điểm C* / SAW</span><span class="ab-kv-val mono txt-crimson">${fmtVi(job.topsis.c_star, 4)} · Hạng SAW #${job.topsis.saw_rank}</span></div>
          <div class="ab-kv-row"><span class="ab-kv-key">C1 · Kỹ năng</span><span class="ab-kv-val mono">${fmtVi(cv.C1, 2)}% (Đạt ${fmtVi(sa.earned_weight, 0, 1)}/${fmtVi(sa.total_weight, 0, 1)} trọng số)</span></div>
          <div class="ab-kv-row"><span class="ab-kv-key">C2 · Lương TB</span><span class="ab-kv-val mono">${fmtVi(cv.C2, 2)} triệu (${fmtVi(job.salary_min, 1)} – ${fmtVi(job.salary_max, 1)} triệu)</span></div>
          <div class="ab-kv-row"><span class="ab-kv-key">C3 · Đi lại</span><span class="ab-kv-val mono">${escapeHtml(c3Text)}</span></div>
          <div class="ab-kv-row"><span class="ab-kv-key">C4 · Hồ sơ</span><span class="ab-kv-val mono">${fmtVi(cv.C4, 2)} / 10</span></div>
        </div>
        <div class="ab-card-footer-btns">
          <button type="button" class="ab-btn ab-btn-crimson btn-modal-open-job" data-job-id="${job.id}">Phân tích đầy đủ &amp; Radar →</button>
          <button type="button" class="ab-btn ab-btn-subtle" data-sheet-close>Đóng</button>
        </div>
      `
    );
  }

  function renderRejectedSheetModal() {
    const fr = state.dssResult.filter_report;
    const nonZeroReasons = Object.entries(fr.reason_counts || {}).filter(([, cnt]) => cnt > 0);
    const samples = fr.rejected_jobs_sample || [];
    const subtitle =
      fr.rejected_count === 0
        ? "Không có tin bị loại."
        : samples.length < fr.rejected_count
        ? `Hiện ${samples.length} trong ${fr.rejected_count} tin bị loại.`
        : `Hiển thị đầy đủ ${samples.length} tin bị loại.`;

    return renderDialog(
      `Lý do loại tin (${fr.rejected_count} tin)`,
      subtitle,
      fr.rejected_count === 0
        ? `<div class="ab-subcard" style="text-align:center; padding:24px;">Tất cả ${fr.total_jobs} tin trong danh mục hiện đều đạt điều kiện lọc.</div>`
        : `
          <div class="ab-chip-row">
            ${nonZeroReasons
              .map(
                ([code, cnt]) => `
                <span class="ab-pill ab-pill-xs pill-crimson-soft">
                  ${escapeHtml(fr.reason_labels[code] || code)}: <strong class="mono">${cnt}</strong>
                </span>
              `
              )
              .join("")}
          </div>
          <div class="ab-table-wrap">
            <table class="ab-table">
              <thead>
                <tr>
                  <th>Mã tin</th>
                  <th>Vị trí &amp; Văn phòng</th>
                  <th>Hình thức</th>
                  <th class="num">Khoảng cách</th>
                  <th>Lý do cụ thể bị loại</th>
                </tr>
              </thead>
              <tbody>
                ${samples
                  .map(
                    (rj) => `
                    <tr>
                      <td class="mono" style="font-weight:700; white-space:nowrap;">${escapeHtml(rj.job_code)}</td>
                      <td>
                        <div style="font-weight:600;">${escapeHtml(rj.title)}</div>
                        <div class="txt-muted" style="font-size:11px;">${escapeHtml(rj.company_short || "")} · ${escapeHtml(rj.office_name)}</div>
                      </td>
                      <td><span class="ab-pill ab-pill-xs pill-neutral">${escapeHtml(rj.work_mode)}</span></td>
                      <td class="num">${fmtVi(rj.distance_km, 2)} km</td>
                      <td class="txt-crimson" style="font-weight:500;">${rj.reasons_text.map(escapeHtml).join("; ")}</td>
                    </tr>
                  `
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
        `,
      true
    );
  }

  function renderActiveSheet() {
    if (state.openSheet === "overview-profile") return renderOverviewProfileModal();
    if (state.openSheet === "overview-job") {
      const job = (state.dssResult.ranked_jobs || []).find((j) => j.id === state.sheetJobId);
      if (job) return renderOverviewJobModal(job);
    }
    if (state.openSheet === "rejected") return renderRejectedSheetModal();
    if (state.openSheet === "job") {
      const jobs = state.dssResult.ranked_jobs || [];
      const job = jobs.find((item) => item.id === state.selectedJobId);
      if (job) {
        return renderDialog(
          `#${job.topsis.rank} · ${job.title}`,
          `${job.job_code} · ${job.company_short} · ${job.full_office_address}`,
          renderJobInspector(job, jobs[0], true),
          true
        );
      }
    }
    return "";
  }

  // =========================================================================
  // SCREEN 2: HỒ SƠ & KỸ NĂNG (APPLE BENTO — TO BE AUDITED IN STEP 2)
  // =========================================================================
  function normalizeSearch(text) {
    return String(text || "")
      .normalize("NFD")
      .replace(/\p{M}/gu, "")
      .toLowerCase()
      .replace(/đ/g, "d")
      .replace(/[^\p{L}\p{N}]+/gu, " ")
      .trim();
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
      .filter((w) => normalizeSearch(w.name).includes(q) || normalizeSearch(w.area_note).includes(q))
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
    const provinces = state.snapshot.provinces || [];
    const wardsInProvince = (state.snapshot.wards || []).filter((w) => w.province_code === s.province_code);
    const currentWard = wardsInProvince.find((w) => w.code === s.ward_code) || wardsInProvince[0];
    const currentProv = provinces.find((p) => p.code === s.province_code);
    const majors = state.snapshot.majors || [];
    const skills = state.snapshot.skills || [];
    const stuSkillSet = new Set((s.skill_ids || []).map((x) => Number(x)));
    const legacyCandidates = findLegacyMatches(state.legacyQuery);

    const categories = [
      { key: "ALL", name: "Tất cả nhóm" },
      { key: "Programming", name: "Lập trình" },
      { key: "Web_Mobile", name: "Web & Mobile" },
      { key: "Data_AI", name: "Dữ liệu & AI" },
      { key: "System_DevOps", name: "DevOps" },
      { key: "Embedded_Hardware", name: "Nhúng & TĐH" },
      { key: "Business_Domain", name: "BA & ERP" },
      { key: "SoftSkill", name: "Kỹ năng mềm" },
      { key: "Language", name: "Ngoại ngữ" },
    ].map((cat) => {
      const items = cat.key === "ALL" ? skills : skills.filter((sk) => sk.category === cat.key);
      const picked = items.filter((sk) => stuSkillSet.has(Number(sk.id))).length;
      return {
        ...cat,
        total: items.length,
        picked,
        label: picked > 0 ? `${cat.name} (${picked}/${items.length})` : `${cat.name} (${items.length})`,
      };
    });

    const isSkillFiltered = state.activeSkillCategory !== "ALL" || Boolean(state.skillSearchText.trim());

    const skillQuery = normalizeSearch(state.skillSearchText);
    const filteredSkills = skills.filter((sk) => {
      if (state.activeSkillCategory !== "ALL" && sk.category !== state.activeSkillCategory) return false;
      return normalizeSearch(sk.name).includes(skillQuery);
    });

    const storageText = state.apiConnected ? "Lưu trên máy chủ (SQLite)" : "Lưu trong trình duyệt này";

    return `
      <div class="ab-page-head">
        <div class="ab-page-head-left">
          <h1 class="ab-page-title">${state.isCreatingNew ? "Tạo hồ sơ mới" : "Hồ sơ & Kỹ năng"}</h1>
          <span class="ab-pill pill-white">${escapeHtml(getProfileBadgeText(s))}</span>
        </div>
        <span class="ab-status-pill">
          <span class="ab-dot ${state.apiConnected ? "dot-green" : "dot-amber"}"></span>
          <span>${storageText}</span>
        </span>
      </div>

      ${
        state.saveStatusMessage
          ? `
          <div class="ab-banner ab-banner-${state.saveStatusTone} ab-pop-in" role="status">
            <span>${state.saveStatusTone === "crimson" ? "!" : "✓"} ${escapeHtml(state.saveStatusMessage)}</span>
            ${
              state.saveStatusTone !== "crimson"
                ? `<button type="button" class="ab-btn ab-btn-sm ab-btn-surface btn-goto-page" data-page="ahp">Điều chỉnh thông số →</button>`
                : ""
            }
          </div>
        `
          : ""
      }

      ${
        state.lastClearedSkillIds && state.lastClearedSkillIds.length > 0
          ? `
          <div class="ab-banner ab-banner-amber ab-pop-in" role="status">
            <span>Đã bỏ chọn ${state.lastClearedSkillIds.length} kỹ năng trên bản nháp.</span>
            <button type="button" id="btn-undo-clear-skills" class="ab-btn ab-btn-sm ab-btn-surface">Hoàn tác</button>
          </div>
        `
          : ""
      }

      <div class="ab-grid ab-grid-12 ab-grid-lg">
        <!-- Left 7 Cols -->
        <div class="ab-col-stack lg-span-7">
          <!-- Card 1: Nhận diện & Học vấn -->
          <section class="ab-card ab-stagger" style="--stagger-i:0; display:flex; flex-direction:column; gap:16px;">
            <div class="ab-card-head">
              <div class="ab-card-title-group">
                <span class="ab-card-icon icon-crimson">${icon("badge")}</span>
                <h2 class="ab-card-title">Nhận diện &amp; Học vấn</h2>
              </div>
              <span class="ab-page-sub">Đầu vào tiêu chí C4</span>
            </div>

            <div class="ab-form-grid">
              <div>
                <label for="inp-student-name" class="ab-label">Họ và tên *</label>
                <input id="inp-student-name" type="text" autocomplete="name" required placeholder="Nhập họ và tên sinh viên..." value="${escapeHtml(s.full_name)}" class="ab-input ${state.nameValidationError ? "is-error" : ""}" />
                ${state.nameValidationError ? `<div class="ab-field-error" role="alert">${escapeHtml(state.nameValidationError)}</div>` : ""}
              </div>
              <div>
                <label for="inp-student-code" class="ab-label">Mã sinh viên (tùy chọn)</label>
                <input id="inp-student-code" type="text" placeholder="VD: 20225104" value="${escapeHtml(s.student_code || "")}" class="ab-input mono" />
              </div>
              <div class="ab-field-full">
                <label for="sel-major" class="ab-label">Ngành đào tạo HUST</label>
                <select id="sel-major" class="ab-select">
                  ${majors
                    .map((m) => {
                      const tag =
                        m.domain_group === "IT_HUST"
                          ? "CNTT HUST · 10đ IT"
                          : m.domain_group === "AUTOMATION"
                          ? "TĐH/ĐTVT · 10đ TĐH, 8đ IT"
                          : "Ngành khác · 4đ trái ngành";
                      return `<option value="${m.code}" ${m.code === s.major_code ? "selected" : ""}>${m.code} · ${escapeHtml(m.name)} (${tag})</option>`;
                    })
                    .join("")}
                </select>
              </div>
              <div>
                <label for="inp-gpa" class="ab-label">GPA (thang 4,0)</label>
                <input id="inp-gpa" type="number" step="0.01" min="0" max="4" value="${s.gpa}" class="ab-input mono" />
              </div>
              <div>
                <label for="inp-exp" class="ab-label">Tháng thực tập</label>
                <input id="inp-exp" type="number" step="1" min="0" max="48" value="${s.internship_months}" class="ab-input mono" />
              </div>
              <div>
                <label for="sel-english" class="ab-label">Bậc ngoại ngữ (1–6)</label>
                <select id="sel-english" class="ab-select">
                  ${ENGLISH_TIERS.map(
                    (e) => `<option value="${e.tier}" ${Number(s.english_tier) === e.tier ? "selected" : ""}>${escapeHtml(e.label)}</option>`
                  ).join("")}
                </select>
              </div>
              <div>
                <label for="inp-eng-cert" class="ab-label">Chứng chỉ ngoại ngữ (tùy chọn)</label>
                <input id="inp-eng-cert" type="text" placeholder="VD: IELTS 6.5 / TOEIC 750" value="${escapeHtml(s.english_cert || "")}" class="ab-input" />
              </div>
              <div class="ab-field-full">
                <label for="inp-goal" class="ab-label">Mục tiêu nghề nghiệp (tùy chọn)</label>
                <input id="inp-goal" type="text" placeholder="VD: Kỹ sư Backend / AI tại Hà Nội" value="${escapeHtml(s.career_goal || "")}" class="ab-input" />
              </div>
            </div>
          </section>

          <!-- Card 2: Địa chỉ xuất phát & Tra tên cũ -->
          <section class="ab-card ab-stagger" style="--stagger-i:1; display:flex; flex-direction:column; gap:16px;">
            <div class="ab-card-head">
              <div class="ab-card-title-group">
                <span class="ab-card-icon icon-blue">${icon("location")}</span>
                <h2 class="ab-card-title">Địa chỉ xuất phát &amp; Tra tên cũ</h2>
              </div>
              <span class="ab-pill ab-pill-xs pill-blue-soft">
                ${escapeHtml(currentWard ? currentWard.name : "")}${currentProv ? `, ${escapeHtml(currentProv.name.replace(/^Thành phố\s+/i, ""))}` : ""}
              </span>
            </div>

            <div class="ab-legacy-box">
              <label for="inp-legacy-search" class="ab-label" style="margin-bottom:0;">Tìm địa danh cũ (không dấu, VD: Nga Tu So, Bach Khoa, Cau Giay)</label>
              <div class="ab-legacy-input-row">
                <input id="inp-legacy-search" type="text" placeholder="Nhập tên quận/phường cũ..." value="${escapeHtml(state.legacyQuery)}" class="ab-input ab-input-pill" />
              </div>
              <div class="ab-chip-row">
                ${["Ngã Tư Sở", "Bách Khoa", "Quận Cầu Giấy", "Hòa Lạc", "Quận 1", "TP. Thủ Đức"]
                  .map((kw) => `<button type="button" class="ab-choice-pill surface legacy-q-chip" data-kw="${kw}">${kw}</button>`)
                  .join("")}
              </div>
              ${
                legacyCandidates.length > 0
                  ? `
                  <div class="ab-legacy-results">
                    ${legacyCandidates
                      .map(
                        (cand) => `
                        <div class="ab-legacy-item ab-pop-in">
                          <div>
                            <div style="font-size:12.5px; font-weight:600;">${escapeHtml(cand.ward_name)} — ${escapeHtml(cand.province_name)}</div>
                            <div class="txt-muted" style="font-size:11.5px;">${escapeHtml(cand.hint_note)}</div>
                          </div>
                          <button type="button" class="ab-btn ab-btn-sm ab-btn-blue-soft btn-pick-legacy" data-prov="${cand.province_code}" data-ward="${cand.ward_code}">
                            Xác nhận
                          </button>
                        </div>
                      `
                      )
                      .join("")}
                  </div>
                `
                  : state.legacyQuery.trim()
                  ? `<p class="ab-page-sub" role="status">Không thấy địa danh cũ phù hợp — hãy chọn tỉnh/phường thủ công bên dưới.</p>`
                  : ""
              }
            </div>

            <div class="ab-form-grid">
              <div>
                <label for="sel-province" class="ab-label">Tỉnh / Thành phố</label>
                <select id="sel-province" class="ab-select">
                  ${provinces.map((p) => `<option value="${p.code}" ${p.code === s.province_code ? "selected" : ""}>${escapeHtml(p.name)}</option>`).join("")}
                </select>
              </div>
              <div>
                <label for="sel-ward" class="ab-label">Xã / Phường / Đặc khu</label>
                <select id="sel-ward" class="ab-select">
                  ${wardsInProvince.map((w) => `<option value="${w.code}" ${w.code === (currentWard && currentWard.code) ? "selected" : ""}>${escapeHtml(w.name)}</option>`).join("")}
                </select>
              </div>
              <div class="ab-field-full">
                <label for="inp-street" class="ab-label">Số nhà, tên đường, ngõ hoặc thôn (tùy chọn)</label>
                <input id="inp-street" type="text" placeholder="VD: Số 1 Đại Cồ Việt" value="${escapeHtml(s.street_address || "")}" class="ab-input" />
              </div>
              ${
                currentWard && currentWard.area_note
                  ? `<div class="ab-field-full ab-area-note">Khu vực tham chiếu của <strong>${escapeHtml(currentWard.name)}</strong>: ${escapeHtml(currentWard.area_note)}</div>`
                  : ""
              }
            </div>
          </section>

          <!-- Card 3: Điều kiện mong muốn -->
          <section class="ab-card ab-stagger" style="--stagger-i:2; display:flex; flex-direction:column; gap:16px;">
            <div class="ab-card-head">
              <div class="ab-card-title-group">
                <span class="ab-card-icon icon-green">${icon("tune")}</span>
                <h2 class="ab-card-title">Điều kiện mong muốn</h2>
              </div>
              <span class="ab-page-sub">Onsite/Hybrid xét ≤ 50 km</span>
            </div>

            <div class="ab-form-grid">
              <div class="ab-range-box">
                <div class="ab-range-head">
                  <label for="inp-min-sal" class="txt-muted" style="font-weight:500;">Lương sàn kỳ vọng</label>
                  <strong id="min-sal-value" class="mono">${fmtVi(c.min_expected_salary, 1)} triệu</strong>
                </div>
                <input id="inp-min-sal" type="range" min="0" max="${Math.max(35, c.min_expected_salary)}" step="0.5" value="${c.min_expected_salary}" class="ab-range" />
              </div>
              <div class="ab-range-box">
                <div class="ab-range-head">
                  <label for="inp-max-rad" class="txt-muted" style="font-weight:500;">Bán kính tối đa</label>
                  <strong id="max-rad-value" class="mono">${fmtVi(c.max_radius_km, 0, 1)} km</strong>
                </div>
                <input id="inp-max-rad" type="range" min="${Math.min(5, c.max_radius_km)}" max="50" step="0.5" value="${c.max_radius_km}" class="ab-range" />
              </div>
            </div>

            <div class="ab-chip-row">
              <span class="ab-label" style="margin:0 4px 0 0;">Hình thức:</span>
              ${Object.entries(WORK_MODE_LABELS)
                .map(
                  ([val, lbl]) => `
                  <button type="button" class="ab-choice-pill btn-seg-mode ${c.preferred_work_mode === val ? "active" : ""}" data-mode="${val}" aria-pressed="${c.preferred_work_mode === val}">
                    ${lbl}
                  </button>
                `
                )
                .join("")}
            </div>

            <div class="ab-chip-row">
              <span class="ab-label" style="margin:0 4px 0 0;">Cấp độ vị trí:</span>
              ${ALL_LEVELS.map((lv) => {
                const active = c.levels.includes(lv);
                return `
                  <button type="button" class="ab-choice-pill btn-toggle-level ${active ? "active" : ""}" data-lv="${lv}" aria-pressed="${active}">
                    ${active ? "✓ " : ""}${lv}
                  </button>
                `;
              }).join("")}
            </div>

            <div class="ab-switch-card">
              <div>
                <div style="font-size:13px; font-weight:600;">Xem mở rộng cả tin chưa đủ yêu cầu tuyển dụng</div>
                <div class="ab-page-sub">Giữ lại tin thiếu kỹ năng bắt buộc, GPA, ngoại ngữ hoặc kinh nghiệm kèm nhãn cảnh báo</div>
              </div>
              <button
                id="btn-profile-soft-toggle"
                type="button"
                role="switch"
                aria-checked="${c.allow_soft_mismatch}"
                aria-label="Xem mở rộng cả tin chưa đủ yêu cầu tuyển dụng"
                class="ab-switch"
              >
                <span class="ab-switch-knob"></span>
              </button>
            </div>
          </section>
        </div>

        <!-- Right 5 Cols Sticky: Kỹ năng đã có & Hành động -->
        <div class="ab-col-stack lg-span-5 lg-sticky ab-stagger" style="--stagger-i:1;">
          <section class="ab-card" style="display:flex; flex-direction:column; gap:14px;">
            <div class="ab-card-head">
              <div class="ab-card-title-group">
                <span class="ab-card-icon icon-crimson">${icon("checklist")}</span>
                <h2 class="ab-card-title">Kỹ năng đã có</h2>
              </div>
              <div style="display:flex; align-items:center; gap:10px;">
                <span class="ab-pill ab-pill-xs pill-crimson-soft mono">${stuSkillSet.size} / ${skills.length}</span>
                <button id="btn-clear-skills" type="button" class="txt-muted" style="font-size:12px; font-weight:600;" ${stuSkillSet.size === 0 ? "disabled" : ""}>Bỏ chọn hết</button>
              </div>
            </div>

            <div class="ab-skill-toolbar">
              <div class="ab-skill-search-wrap">
                <span class="ab-skill-search-ico" aria-hidden="true">${icon("search", "ab-icon-sm")}</span>
                <input
                  id="inp-skill-search"
                  type="search"
                  aria-label="Tìm kỹ năng"
                  placeholder="Tìm kỹ năng (Python, SQL...)"
                  value="${escapeHtml(state.skillSearchText)}"
                  class="ab-input ab-input-pill ab-skill-search-input"
                />
              </div>
              <select
                id="sel-skill-cat"
                class="ab-select ab-skill-cat-select"
                aria-label="Lọc theo nhóm kỹ năng"
                title="Lọc theo nhóm kỹ năng"
              >
                ${categories
                  .map(
                    (cat) => `
                    <option value="${cat.key}" ${state.activeSkillCategory === cat.key ? "selected" : ""}>
                      ${escapeHtml(cat.label)}
                    </option>
                  `
                  )
                  .join("")}
              </select>
            </div>

            <div class="ab-skills-tray">
              <div class="ab-skills-tray-head">
                <span class="ab-skills-tray-title">Tích chọn kỹ năng của bạn</span>
                <div class="ab-skills-tray-meta">
                  <span class="mono txt-muted" style="font-size:11px;">${filteredSkills.length} mục</span>
                  ${
                    isSkillFiltered
                      ? `<button id="btn-reset-skill-filter" type="button" class="ab-skill-reset-link">Xem tất cả</button>`
                      : ""
                  }
                </div>
              </div>
              <div class="ab-skills-cloud">
                ${
                  filteredSkills.length === 0
                    ? `<p class="ab-page-sub" role="status" style="padding:8px 2px;">Không tìm thấy kỹ năng phù hợp.</p>`
                    : filteredSkills
                        .map((sk) => {
                          const selected = stuSkillSet.has(Number(sk.id));
                          return `
                            <button type="button" class="ab-skill-chip ${selected ? "selected" : ""}" data-skill-id="${sk.id}" aria-pressed="${selected}">
                              <span class="ab-skill-mark" aria-hidden="true">${selected ? "✓" : "+"}</span><span>${escapeHtml(sk.name)}</span>
                            </button>
                          `;
                        })
                        .join("")
                }
              </div>
            </div>

            <div class="ab-card-footer-actions">
              <div style="display:flex; align-items:center; justify-content:space-between; font-size:11.5px; color:var(--text-muted);">
                <span>Chế độ lưu: <strong>${storageText}</strong></span>
                <span class="mono">${state.dssResult.filter_report.eligible_count}/${state.dssResult.filter_report.total_jobs} tin</span>
              </div>
              <div class="ab-card-footer-btns">
                <button id="btn-save-profile" type="button" class="ab-btn ab-btn-crimson ab-btn-lg ${state.savingProfile ? "is-loading" : ""}" ${state.savingProfile ? "disabled" : ""}>
                  ${state.savingProfile ? "Đang lưu…" : "Lưu hồ sơ"}
                </button>
                <button id="btn-run-now" type="button" class="ab-btn ab-btn-subtle ab-btn-lg">
                  Điều chỉnh thông số →
                </button>
              </div>
            </div>
          </section>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // SCREEN 3: TRỌNG SỐ AHP (APPLE BENTO — TO BE AUDITED IN STEP 3)
  // =========================================================================
  function getPairRatios(value) {
    const ratios = [...AHP_RATIOS, 1, ...AHP_RATIOS.map((ratio) => 1 / ratio)];
    for (const current of [value, 1 / value]) {
      if (!ratios.some((ratio) => Math.abs(ratio - current) < 1e-8)) ratios.push(current);
    }
    return ratios.sort((a, b) => b - a);
  }

  function formatRatioShort(val) {
    if (Math.abs(val - 1.0) < 1e-6) return "1";
    if (val > 1.0) {
      if (Math.abs(val - 4 / 3) < 0.03) return "4/3";
      return fmtVi(val, 0, 2);
    }
    const inv = 1.0 / val;
    if (Math.abs(inv - 4 / 3) < 0.03) return "3/4";
    return `1/${fmtVi(inv, 0, 2)}`;
  }

  function formatPairwiseSummary(val, leftName, rightName) {
    if (Math.abs(val - 1.0) < 1e-6) return "Hai tiêu chí quan trọng ngang nhau (1 : 1)";
    if (val > 1.0) return `${leftName} quan trọng gấp ${formatRatioShort(val)} lần ${rightName}`;
    return `${rightName} quan trọng gấp ${formatRatioShort(1.0 / val)} lần ${leftName}`;
  }

  function renderAhpPage(ahp = state.dssResult.ahp) {
    const criteria = state.dssResult.criteria;
    const presets = Object.values(state.snapshot.ahp_presets || {});
    const activePresetObj = state.activeAhpPreset ? state.snapshot.ahp_presets[state.activeAhpPreset] : null;

    const pairs = [];
    for (let i = 0; i < 4; i++) {
      for (let j = i + 1; j < 4; j++) pairs.push([i, j]);
    }

    return `
      <div class="ab-page-head" style="margin-bottom:14px;">
        <h1 class="ab-page-title">Trọng số AHP</h1>
        <button id="btn-test-inconsistent" type="button" class="ab-btn ab-btn-sm ab-btn-outline-crimson">
          Thử tạo mâu thuẫn (CR ≥ 10%)
        </button>
      </div>

      ${
        state.saveStatusMessage
          ? `
          <div class="ab-banner ab-banner-${state.saveStatusTone} ab-pop-in" role="status">
            <span>✓ ${escapeHtml(state.saveStatusMessage)} Hãy điều chỉnh trọng số ưu tiên bên dưới rồi bấm <strong>Áp dụng &amp; xem kết quả gợi ý</strong>.</span>
            <button type="button" id="btn-dismiss-save-banner" class="ab-btn ab-btn-sm ab-btn-surface">Đã hiểu</button>
          </div>
        `
          : ""
      }

      <div class="ab-chip-row ab-stagger" style="--stagger-i:0; margin-bottom:20px;">
        ${presets
          .map(
            (p) => `
            <button type="button" class="ab-choice-pill surface persona-bento-card ${state.activeAhpPreset === p.key ? "active" : ""}" data-preset="${p.key}" aria-pressed="${state.activeAhpPreset === p.key}" title="${escapeHtml(p.description)}">
              ${escapeHtml(p.name)}
            </button>
          `
          )
          .join("")}
      </div>

      <div class="ab-grid ab-grid-12 ab-grid-lg">
        <!-- Left 7 Cols: 6 Pairwise Sliders + 4x4 Matrix -->
        <div class="ab-col-stack lg-span-7">
          <section class="ab-card ab-stagger" style="--stagger-i:1; display:flex; flex-direction:column; gap:16px;">
            <div class="ab-card-head">
              <div class="ab-card-title-group">
                <span class="ab-card-icon icon-blue">${icon("tune")}</span>
                <h2 class="ab-card-title">So sánh 6 cặp tiêu chí</h2>
              </div>
              <span id="ahp-mode-tag" class="ab-pill ab-pill-xs pill-neutral">
                ${!ahp.is_consistent ? "Ma trận mâu thuẫn" : activePresetObj ? `Preset: ${escapeHtml(activePresetObj.name)}` : "Ma trận tùy chỉnh"}
              </span>
            </div>

            <div class="ahp-pair-stack">
              ${pairs
                .map(([i, j]) => {
                  const ci = criteria[i];
                  const cj = criteria[j];
                  const curVal = state.ahpMatrix[i][j];
                  const ratios = getPairRatios(curVal);
                  const stepIdx = ratios.findIndex((ratio) => Math.abs(ratio - curVal) < 1e-8);
                  const summary = formatPairwiseSummary(curVal, `${ci.code} (${ci.short_name})`, `${cj.code} (${cj.short_name})`);
                  return `
                    <div class="ahp-pair-item">
                      <div class="ahp-pair-top">
                        <span style="font-weight:600;">${ci.code} · ${escapeHtml(ci.short_name)} vs ${cj.code} · ${escapeHtml(cj.short_name)}</span>
                        <span class="mono txt-crimson pair-ratio-val" style="font-weight:700;">${formatRatioShort(curVal)}</span>
                      </div>
                      <input
                        type="range"
                        min="0"
                        max="${ratios.length - 1}"
                        step="1"
                        value="${stepIdx}"
                        class="ab-range ahp-dual-slider"
                        data-row="${i}"
                        data-col="${j}"
                        data-ratios="${ratios.join(",")}"
                        aria-label="${escapeHtml(ci.short_name)} so với ${escapeHtml(cj.short_name)}"
                        aria-valuetext="${escapeHtml(summary)}"
                      />
                      <div class="ahp-pair-desc pairwise-summary">${escapeHtml(summary)}</div>
                    </div>
                  `;
                })
                .join("")}
            </div>
          </section>

          <section class="ab-card ab-stagger" data-ahp-live="matrix" style="--stagger-i:3; display:flex; flex-direction:column; gap:14px;">
            <div class="ab-card-head">
              <h2 class="ab-card-title">Ma trận so sánh cặp 4×4</h2>
              <span class="ab-page-sub">Đồng bộ 2 chiều với 6 thanh kéo phía trên</span>
            </div>

            <div class="ab-table-wrap">
              <table class="ab-table">
                <thead>
                  <tr>
                    <th>Tiêu chí</th>
                    ${criteria.map((c) => `<th class="center">${c.code} · ${escapeHtml(c.short_name)}</th>`).join("")}
                    <th class="num">w_i</th>
                  </tr>
                </thead>
                <tbody>
                  ${criteria
                    .map(
                      (rc, i) => `
                      <tr>
                        <td style="font-weight:600; white-space:nowrap;">${rc.code} · ${escapeHtml(rc.short_name)}</td>
                        ${criteria
                          .map((cc, j) => {
                            const val = state.ahpMatrix[i][j];
                            if (i === j) return `<td class="center mono txt-muted">1</td>`;
                            if (i < j) {
                              return `
                                <td class="center">
                                  <select class="ab-matrix-select saaty-select" data-row="${i}" data-col="${j}" aria-label="${escapeHtml(rc.short_name)} so với ${escapeHtml(cc.short_name)}">
                                    ${getPairRatios(val)
                                      .reverse()
                                      .map((ratio) => {
                                        const sel = Math.abs(ratio - val) < 1e-8;
                                        return `<option value="${ratio}" ${sel ? "selected" : ""}>${formatRatioShort(ratio)}</option>`;
                                      })
                                      .join("")}
                                  </select>
                                </td>
                              `;
                            }
                            return `<td class="center mono txt-muted">${formatRatioShort(val)}</td>`;
                          })
                          .join("")}
                        <td class="num ${CRIT_META[rc.code].txt}" style="font-weight:700;">${fmtVi(ahp.weights[i] * 100, 1)}%</td>
                      </tr>
                    `
                    )
                    .join("")}
                </tbody>
              </table>
            </div>

            <div class="ab-accordion">
              <button
                id="btn-toggle-ahp-norm"
                type="button"
                class="ab-accordion-trigger"
                aria-expanded="${state.ahpNormOpen ? "true" : "false"}"
                aria-controls="ahp-norm-panel"
              >
                <span class="ab-accordion-chevron" aria-hidden="true">▸</span>
                <span>Xem ma trận AHP chuẩn hóa theo cột &amp; vector nhất quán λ_i</span>
              </button>
              <div id="ahp-norm-panel" class="ab-accordion-panel ${state.ahpNormOpen ? "is-open" : ""}">
                <div class="ab-accordion-inner">
                  <div class="ab-table-wrap" style="margin-top:12px;">
                    <table class="ab-table">
                      <thead>
                        <tr>
                          <th>Tiêu chí</th>
                          ${criteria.map((c) => `<th class="num">${c.code}</th>`).join("")}
                          <th class="num">λ_i</th>
                        </tr>
                      </thead>
                      <tbody>
                        ${ahp.normalized_matrix
                          .map(
                            (row, idx) => `
                            <tr>
                              <td style="font-weight:600;">${criteria[idx].code} · ${escapeHtml(criteria[idx].short_name)}</td>
                              ${row.map((v) => `<td class="num">${fmtVi(v, 4)}</td>`).join("")}
                              <td class="num" style="font-weight:600;">${fmtVi(ahp.consistency_vector[idx], 4)}</td>
                            </tr>
                          `
                          )
                          .join("")}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>

        <!-- Right 5 Cols Sticky: Consistency & Resulting Weights -->
        <div class="ab-col-stack lg-span-5 lg-sticky ab-stagger" style="--stagger-i:2;" data-ahp-live="summary">
          <section class="ab-card" style="display:flex; flex-direction:column; gap:18px;">
            <div class="ab-card-head">
              <h2 class="ab-card-title">Độ nhất quán &amp; Trọng số</h2>
              <span class="ab-pill ${ahp.is_consistent ? "pill-green-soft" : "pill-crimson-soft"} mono">
                CR = ${fmtVi(ahp.cr * 100, 1)}% · ${ahp.is_consistent ? "Hợp lệ" : "Mâu thuẫn"}
              </span>
            </div>

            ${
              !ahp.is_consistent
                ? `
                <div class="ahp-warning-box ab-pop-in" role="alert">
                  <div style="font-size:12.5px; font-weight:700; color:var(--crimson);">Ma trận đang mâu thuẫn (CR ≥ 10%)</div>
                  <div style="font-size:12px;">Cần chỉnh lại tỷ lệ so sánh để đưa CR xuống dưới 10% trước khi xem xếp hạng.</div>
                  <div>
                    <button id="btn-balance-ahp" type="button" class="ab-btn ab-btn-sm ab-btn-crimson">Cân bằng tự động</button>
                  </div>
                  ${(ahp.inconsistency_hints || [])
                    .map(
                      (h) => `
                      <div class="ahp-hint-row">
                        <span>${escapeHtml(h.message)}</span>
                        <button type="button" class="ab-btn ab-btn-sm ab-btn-surface btn-fix-ahp" data-row="${h.row_index}" data-col="${h.col_index}" data-val="${h.suggested_value}">
                          Sửa ${fmtVi(h.suggested_value, 0, 2)}
                        </button>
                      </div>
                    `
                    )
                    .join("")}
                </div>
              `
                : ""
            }

            <div class="ab-bar-list">
              ${criteria
                .map((c, i) => {
                  const m = CRIT_META[c.code];
                  return `
                    <div class="ab-bar-row">
                      <span class="ab-bar-label" style="width:94px;">${c.code} · ${escapeHtml(m.short)}</span>
                      <div class="ab-bar-track ab-bar-track-md">
                        <div class="ab-bar-fill ${m.fill}" style="width:${(ahp.weights[i] * 100).toFixed(1)}%;"></div>
                      </div>
                      <span class="ab-bar-val">${fmtVi(ahp.weights[i] * 100, 1)}%</span>
                    </div>
                  `;
                })
                .join("")}
            </div>

            <div class="ahp-metrics-3">
              <div class="ahp-metric-tile">
                <div class="ahp-metric-label">λ_max</div>
                <div class="ahp-metric-val">${fmtVi(ahp.lambda_max, 3)}</div>
              </div>
              <div class="ahp-metric-tile">
                <div class="ahp-metric-label">CI (RI=0,90)</div>
                <div class="ahp-metric-val">${fmtVi(ahp.ci, 3)}</div>
              </div>
              <div class="ahp-metric-tile">
                <div class="ahp-metric-label">CR</div>
                <div class="ahp-metric-val ${ahp.is_consistent ? "txt-green" : "txt-crimson"}">${fmtVi(ahp.cr, 3)}</div>
              </div>
            </div>

            <button type="button" class="ab-btn ab-btn-crimson ab-btn-lg ab-btn-block btn-goto-page" data-page="jobs" data-ahp-apply ${ahp.is_consistent ? "" : "disabled"}>
              Áp dụng &amp; xem kết quả gợi ý →
            </button>
          </section>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // SCREEN 4: GỢI Ý VIỆC LÀM & INSPECTOR (APPLE BENTO — TO BE AUDITED IN STEP 4)
  // =========================================================================
  function renderJobInspector(selectedJob, top1Job, inModal = false) {
    const cv = selectedJob.evaluation.criteria_values;
    const dist = selectedJob.evaluation.distance_info;
    const sa = selectedJob.evaluation.skill_analysis;
    const pb = selectedJob.evaluation.profile_breakdown;
    const c3Sub =
      selectedJob.work_mode === "Remote"
        ? `VP cách ${fmtVi(dist.office_distance_km_display, 2)} km ước tính`
        : `${fmtVi(dist.office_distance_km_display, 2)} km ước tính (${selectedJob.work_mode})`;

    // Structured evidence (prioritizes skill_analysis so extended mode never contradicts mandatory_missing_count)
    const strengths = [];
    const warnings = [...(selectedJob.soft_warnings || [])];
    if (sa.total_required === 0) {
      strengths.push("Tin không yêu cầu kỹ năng cứng đầu vào (mặc định C1 = 100%).");
    } else if (sa.mandatory_missing_count === 0) {
      strengths.push(`Đáp ứng đủ 100% kỹ năng bắt buộc (${sa.matched_count}/${sa.total_required} kỹ năng, trọng số ${fmtVi(sa.earned_weight, 0, 1)}/${fmtVi(sa.total_weight, 0, 1)}).`);
    } else {
      warnings.unshift(`Còn thiếu ${sa.mandatory_missing_count} kỹ năng bắt buộc (đạt ${sa.matched_count}/${sa.total_required} kỹ năng).`);
    }
    strengths.push(`Lương trung bình ${fmtVi(cv.C2, 2)} tr/tháng (dải ${fmtVi(selectedJob.salary_min, 1)}–${fmtVi(selectedJob.salary_max, 1)} tr).`);
    strengths.push(`Điểm Hồ sơ C4 = ${fmtVi(cv.C4, 2)}/10 (Ngành ${fmtVi(pb.major_score, 1)} · KN ${fmtVi(pb.experience_score, 1)} · NN ${fmtVi(pb.english_score, 1)} · GPA ${fmtVi(pb.gpa_score, 1)}).`);

    const bodyHtml = `
      ${
        selectedJob.soft_warnings && selectedJob.soft_warnings.length
          ? `<div class="ab-banner ab-banner-amber" style="margin-bottom:0;"><span>Thiếu yêu cầu tuyển dụng: ${escapeHtml(selectedJob.soft_warnings.join(" · "))}</span></div>`
          : ""
      }

      <div class="ab-insp-grid4">
        <div class="ab-insp-kpi">
          <div class="ab-insp-kpi-label">C1 · Kỹ năng</div>
          <div class="ab-insp-kpi-val txt-crimson">${fmtVi(cv.C1, 2)}%</div>
          <div class="ab-insp-kpi-sub">Trọng số ${fmtVi(sa.earned_weight, 0, 1)}/${fmtVi(sa.total_weight, 0, 1)}</div>
        </div>
        <div class="ab-insp-kpi">
          <div class="ab-insp-kpi-label">C2 · Lương TB</div>
          <div class="ab-insp-kpi-val txt-green">${fmtVi(cv.C2, 2)} tr</div>
          <div class="ab-insp-kpi-sub">Dải ${fmtVi(selectedJob.salary_min, 1)}–${fmtVi(selectedJob.salary_max, 1)} tr</div>
        </div>
        <div class="ab-insp-kpi">
          <div class="ab-insp-kpi-label">C3 · Đi lại xếp hạng</div>
          <div class="ab-insp-kpi-val txt-blue">${fmtVi(cv.C3, 0, 2)} km</div>
          <div class="ab-insp-kpi-sub">${escapeHtml(c3Sub)}</div>
        </div>
        <div class="ab-insp-kpi">
          <div class="ab-insp-kpi-label">C4 · Hồ sơ</div>
          <div class="ab-insp-kpi-val txt-amber">${fmtVi(cv.C4, 2)} / 10</div>
          <div class="ab-insp-kpi-sub">YC: GPA ≥ ${fmtVi(selectedJob.min_gpa, 2)}, Bậc ${selectedJob.min_english_tier}, ${selectedJob.min_exp_months}th</div>
        </div>
      </div>

      <div class="ab-insp-skills-box">
        <div class="ab-insp-skills-head">
          <span style="font-size:12px; font-weight:700;">Kỹ năng yêu cầu (${sa.matched_count}/${sa.total_required})</span>
          <span class="ab-pill ab-pill-xs ${sa.mandatory_missing_count === 0 ? "pill-green-soft" : "pill-amber-soft"}">
            ${sa.total_required === 0 ? "Không yêu cầu cứng" : sa.mandatory_missing_count === 0 ? "Đủ kỹ năng bắt buộc" : `Thiếu ${sa.mandatory_missing_count} bắt buộc`}
          </span>
        </div>
        <div class="ab-chip-row">
          ${
            sa.total_required === 0
              ? `<span class="ab-pill ab-pill-xs pill-green-soft">✓ Không yêu cầu kỹ năng cứng</span>`
              : ""
          }
          ${sa.matched_skills
            .map(
              (sk) =>
                `<span class="ab-pill ab-pill-xs pill-green-soft">✓ ${escapeHtml(sk.skill_name)} (×${sk.weight})</span>`
            )
            .join("")}
          ${sa.missing_skills
            .map(
              (sk) =>
                `<span class="ab-pill ab-pill-xs ${sk.is_mandatory ? "pill-crimson-soft" : "pill-amber-soft"}">✕ ${escapeHtml(sk.skill_name)} (${sk.is_mandatory ? "Bắt buộc ×" + sk.weight : "Ưu tiên ×" + sk.weight})</span>`
            )
            .join("")}
        </div>
      </div>

      ${buildRadar4ChartSVG(selectedJob, top1Job)}

      <div class="ab-insp-grid4">
        <div class="ab-insp-kpi" style="text-align:center;">
          <div class="ab-insp-kpi-label">Khoảng cách tới A+ (D+)</div>
          <div class="ab-insp-kpi-val txt-green" style="font-size:15px;">${fmtVi(selectedJob.topsis.d_plus, 5)}</div>
        </div>
        <div class="ab-insp-kpi" style="text-align:center;">
          <div class="ab-insp-kpi-label">Khoảng cách tới A− (D−)</div>
          <div class="ab-insp-kpi-val txt-blue" style="font-size:15px;">${fmtVi(selectedJob.topsis.d_minus, 5)}</div>
        </div>
      </div>

      <div class="ab-subcard">
        <div style="font-size:11px; font-weight:600; color:var(--amber); margin-bottom:4px;">CÔNG THỨC ĐIỂM HỒ SƠ C4</div>
        <div class="mono" style="font-size:12px; font-weight:600;">${escapeHtml(pb.formula_text.replace(/\./g, ","))}</div>
      </div>

      <ul class="ab-evidence-list">
        ${strengths.map((s) => `<li class="txt-green"><span>✓</span><span>${escapeHtml(s)}</span></li>`).join("")}
        ${warnings.map((w) => `<li class="txt-amber"><span>•</span><span>${escapeHtml(w)}</span></li>`).join("")}
      </ul>
    `;

    const headHtml = `
      <div class="ab-insp-head ${inModal ? "ab-insp-head-modal" : ""}">
        <div style="min-width:0;">
          <div class="ab-chip-row" ${inModal ? "" : 'style="margin-bottom:6px;"'}>
            <span class="ab-pill ab-pill-xs pill-crimson-solid mono">#${selectedJob.topsis.rank} TOPSIS</span>
            <span class="ab-pill ab-pill-xs pill-ink mono">${escapeHtml(selectedJob.job_code)}</span>
            <span class="ab-pill ab-pill-xs pill-neutral">${escapeHtml(selectedJob.level)}</span>
            <span class="ab-pill ab-pill-xs pill-neutral">${escapeHtml(selectedJob.work_mode)}</span>
          </div>
          ${
            inModal
              ? ""
              : `
                <h2 style="font-size:17px; font-weight:700; line-height:1.28;">${escapeHtml(selectedJob.title)}</h2>
                <p class="ab-page-sub" style="margin-top:2px;">${escapeHtml(selectedJob.company_short)} · ${escapeHtml(selectedJob.full_office_address)}</p>
              `
          }
        </div>
        <div style="text-align:right; flex-shrink:0;">
          <div style="font-size:11px; color:var(--text-muted); font-weight:500;">Điểm C*</div>
          <div class="mono txt-crimson" style="font-size:23px; font-weight:700; line-height:1.15;">${fmtVi(selectedJob.topsis.c_star, 4)}</div>
          <div class="mono txt-muted" style="font-size:11px; margin-top:2px;">SAW #${selectedJob.topsis.saw_rank}</div>
        </div>
      </div>
    `;

    if (inModal) {
      return `${headHtml}${bodyHtml}`;
    }

    return `${headHtml}<div class="ab-insp-scroll">${bodyHtml}</div>`;
  }

  function renderJobsPage() {
    const res = state.dssResult;
    if (!res.ahp.is_consistent) return renderAhpWarning("Gợi ý việc làm");
    const fr = res.filter_report;
    const jobs = res.ranked_jobs || [];
    const selectedJob = jobs.find((j) => j.id === state.selectedJobId) || jobs[0] || null;
    const top1Job = jobs[0] || null;

    return `
      <div class="ab-page-head">
        <div class="ab-page-head-stack">
          <h1 class="ab-page-title">Gợi ý việc làm</h1>
          <p class="ab-page-sub">
            ${fr.allow_soft_mismatch ? `${fr.eligible_count} tin đang xét (mở rộng)` : `${fr.eligible_count} / ${fr.total_jobs} tin đủ điều kiện`}
            · ${escapeHtml(res.student.ward_name || res.student.full_address)} · ≤ ${fmtVi(fr.max_radius_km, 0, 1)} km · ≥ ${fmtVi(fr.min_expected_salary, 1)} tr
          </p>
        </div>

        <div class="ab-page-actions">
          <div class="ab-ext-pill">
            <span>Xem mở rộng</span>
            <button
              id="btn-jobs-ext-toggle"
              type="button"
              role="switch"
              aria-checked="${fr.allow_soft_mismatch}"
              aria-label="Bật xem mở rộng các tin thiếu yêu cầu tuyển dụng"
              class="ab-switch"
            >
              <span class="ab-switch-knob"></span>
            </button>
          </div>
          <button id="btn-open-rejected-sheet" type="button" class="ab-btn ab-btn-surface">
            Xem lý do loại (${fr.rejected_count} tin)
          </button>
          <button type="button" class="ab-btn ab-btn-surface btn-goto-page" data-page="math">
            Ma trận toán học →
          </button>
        </div>
      </div>

      ${
        jobs.length === 0
          ? `
          <section class="ab-card ab-empty-card">
            <span class="ab-card-icon icon-blue" style="width:44px; height:44px;">${icon("search", "ab-icon-lg")}</span>
            <h2 style="font-size:17px; font-weight:700;">Chưa có việc làm thỏa mãn đồng thời mọi điều kiện lọc (0 tin)</h2>
            <p class="ab-page-sub" style="max-width:560px;">
              Hệ thống giữ nguyên tiêu chuẩn bạn đã đặt. Bạn có thể bật <strong>Xem mở rộng</strong>, mở danh sách lý do loại tin, cập nhật hồ sơ hoặc thử Phòng Lab What-If.
            </p>
            <div class="ab-page-actions" style="margin-top:8px;">
              <button type="button" class="ab-btn ab-btn-crimson btn-goto-page" data-page="profile">Chỉnh Hồ sơ &amp; Kỹ năng</button>
              <button type="button" class="ab-btn ab-btn-surface btn-goto-page" data-page="whatif">Mở Phòng Lab What-If</button>
            </div>
          </section>
        `
          : `
          <div class="ab-split-jobs">
            <section class="ab-job-list ab-stagger" style="--stagger-i:0;" aria-label="Danh sách việc làm xếp hạng">
              ${jobs
                .map((job) => {
                  const rk = job.topsis.rank;
                  const cv = job.evaluation.criteria_values;
                  const dist = job.evaluation.distance_info;
                  const isSel = selectedJob && job.id === selectedJob.id;
                  return `
                    <button
                      type="button"
                      class="ab-job-card ${isSel ? "selected" : ""}"
                      data-job-id="${job.id}"
                      aria-current="${isSel ? "true" : "false"}"
                    >
                      <div class="ab-job-card-top">
                        <div class="ab-chip-row">
                          <span class="ab-pill ab-pill-xs ${rk === 1 ? "pill-crimson-solid" : "pill-ink"} mono">#${rk}</span>
                          <span class="mono txt-muted" style="font-size:11.5px;">${escapeHtml(job.job_code)} · SAW #${job.topsis.saw_rank}</span>
                          <span class="ab-pill ab-pill-xs pill-neutral">${escapeHtml(job.work_mode)}</span>
                        </div>
                        <span class="mono txt-crimson" style="font-size:13.5px; font-weight:700;">C* ${fmtVi(job.topsis.c_star, 4)}</span>
                      </div>

                      <div class="ab-job-card-title">${escapeHtml(job.title)}</div>
                      <div class="ab-job-card-org">${escapeHtml(job.company_short)} · ${escapeHtml(job.office_name)} · ${fmtVi(dist.office_distance_km_display, 2)} km ước tính</div>

                      ${
                        job.soft_warnings && job.soft_warnings.length
                          ? `<div style="margin-top:2px;"><span class="ab-pill ab-pill-xs pill-amber-soft">Thiếu yêu cầu tuyển dụng</span></div>`
                          : ""
                      }

                      <div class="ab-job-card-metrics">
                        <div>C1<strong>${fmtVi(cv.C1, 1)}%</strong></div>
                        <div>C2<strong>${fmtVi(cv.C2, 2)} tr</strong></div>
                        <div>C3<strong>${fmtVi(cv.C3, 0, 1)} km</strong></div>
                        <div>C4<strong>${fmtVi(cv.C4, 2)}/10</strong></div>
                      </div>
                    </button>
                  `;
                })
                .join("")}
            </section>

            ${
              selectedJob
                ? `<aside class="ab-card ab-desktop-inspector ab-stagger" style="--stagger-i:1;" aria-label="Phân tích chi tiết việc làm"><div class="ab-insp-shell">${renderJobInspector(selectedJob, top1Job)}</div></aside>`
                : ""
            }
          </div>
        `
      }
    `;
  }

  // =========================================================================
  // SCREEN 5: PHÒNG LAB WHAT-IF (APPLE BENTO — TO BE AUDITED IN STEP 5)
  // =========================================================================
  function renderWhatIfPage() {
    if (!state.dssResult.ahp.is_consistent) return renderAhpWarning("Phòng Lab What-If");
    const roadmap = state.dssResult.skill_gap_roadmap || [];
    const wif = state.whatIfResult;
    const comparisons = wif ? wif.comparison : [];
    const simEng = state.whatIfEnglishTier ?? state.student.english_tier;
    const simMonths = state.whatIfInternMonths ?? state.student.internship_months;

    return `
      <div class="ab-page-head">
        <div class="ab-page-head-stack">
          <h1 class="ab-page-title">Phòng Lab What-If</h1>
          <p class="ab-page-sub">Mô phỏng nâng cao kỹ năng, ngoại ngữ và thực tập mà không làm thay đổi hồ sơ thật.</p>
        </div>
        <button id="btn-reset-whatif" type="button" class="ab-btn ab-btn-surface">
          ${icon("refresh", "ab-icon-sm")}
          <span>Đặt lại kịch bản gốc</span>
        </button>
      </div>

      <div class="ab-grid ab-grid-12 ab-grid-lg">
        <!-- Left 4 Cols -->
        <section class="ab-card lg-span-4 lg-sticky ab-stagger" style="--stagger-i:0; display:flex; flex-direction:column; gap:16px;">
          <div class="ab-card-head">
            <div class="ab-card-title-group">
              <span class="ab-card-icon icon-green">${icon("science")}</span>
              <h2 class="ab-card-title">Giả định nâng cao hồ sơ</h2>
            </div>
            <span class="ab-pill ab-pill-xs pill-green-soft mono">+${state.whatIfAddedSkillIds.size} KN</span>
          </div>

          <div style="display:flex; flex-direction:column; gap:8px;">
            <span class="ab-label" style="margin-bottom:0;">Kỹ năng từ lộ trình (tối đa 12)</span>
            ${
              roadmap.length === 0
                ? `<div class="ab-subcard ab-page-sub">Chưa có kỹ năng thiếu đề xuất theo bộ lọc hiện tại.</div>`
                : roadmap
                    .map((sk) => {
                      const active = state.whatIfAddedSkillIds.has(Number(sk.skill_id));
                      return `
                        <button type="button" class="ab-whatif-skill-btn btn-whatif-pill ${active ? "active" : ""}" data-skill-id="${sk.skill_id}" aria-pressed="${active}">
                          <div style="display:flex; align-items:center; justify-content:space-between; gap:8px;">
                            <span style="font-size:12.5px; font-weight:700;" class="${active ? "txt-green" : "txt-ink"}">${active ? "✓ " : "+ "}${escapeHtml(sk.skill_name)}</span>
                            <span class="mono txt-muted" style="font-size:11px; font-weight:600; white-space:nowrap; flex-shrink:0;">${sk.unlocks_mandatory_jobs} bắt buộc</span>
                          </div>
                          <div class="txt-muted" style="font-size:11px; margin-top:2px;">
                            Bắt buộc ở <strong>${sk.unlocks_mandatory_jobs}</strong> tin · Ưu tiên ở ${sk.boosts_optional_jobs} tin
                          </div>
                        </button>
                      `;
                    })
                    .join("")
            }
          </div>

          <div class="ab-range-box">
            <div class="ab-range-head">
              <label for="inp-whatif-eng" class="txt-muted" style="font-weight:500;">Bậc ngoại ngữ (gốc: Bậc ${state.student.english_tier})</label>
              <strong id="whatif-eng-value" class="mono">${escapeHtml(getEnglishShort(simEng))}</strong>
            </div>
            <input id="inp-whatif-eng" type="range" min="1" max="6" step="1" value="${simEng}" class="ab-range ab-range-green" />
          </div>

          <div class="ab-range-box">
            <div class="ab-range-head">
              <label for="inp-whatif-exp" class="txt-muted" style="font-weight:500;">Thực tập (gốc: ${state.student.internship_months} tháng)</label>
              <strong id="whatif-exp-value" class="mono">${simMonths} tháng</strong>
            </div>
            <input id="inp-whatif-exp" type="range" min="0" max="${Math.max(24, state.student.internship_months)}" step="1" value="${simMonths}" class="ab-range ab-range-green" />
          </div>
        </section>

        <!-- Right 8 Cols -->
        <div class="ab-col-stack lg-span-8">
          <div class="ab-kpi3-grid">
            <div class="ab-kpi-box ab-stagger" style="--stagger-i:1;">
              <div class="ab-label" style="margin-bottom:0;">Trước mô phỏng</div>
              <div class="ab-kpi-box-val txt-ink">${wif ? wif.baseline_eligible_count : 0}</div>
            </div>
            <div class="ab-kpi-box ab-stagger" style="--stagger-i:2;">
              <div class="ab-label" style="margin-bottom:0;">Sau mô phỏng</div>
              <div class="ab-kpi-box-val txt-green">${wif ? wif.simulated_eligible_count : 0}</div>
            </div>
            <div class="ab-kpi-box ab-stagger" style="--stagger-i:3;">
              <div class="ab-label" style="margin-bottom:0;">Mới đủ điều kiện</div>
              <div class="ab-kpi-box-val txt-blue">${wif && wif.newly_eligible_count > 0 ? `+${wif.newly_eligible_count}` : "0"}</div>
            </div>
          </div>

          <section class="ab-card ab-stagger" style="--stagger-i:4; display:flex; flex-direction:column; gap:14px;">
            <div class="ab-card-head">
              <h2 class="ab-card-title">Biến động thứ hạng (tối đa 30 tin đầu)</h2>
              <span class="ab-page-sub">Kịch bản chỉ chạy trên bộ nhớ</span>
            </div>

            <div class="ab-table-wrap">
              <table class="ab-table">
                <thead>
                  <tr>
                    <th>Hạng mới</th>
                    <th>Trạng thái</th>
                    <th>Vị trí &amp; Văn phòng</th>
                    <th class="num">Khoảng cách</th>
                    <th class="num">C1 cũ → mới</th>
                    <th class="num">C* cũ → mới</th>
                  </tr>
                </thead>
                <tbody>
                  ${
                    comparisons.length === 0
                      ? `<tr><td colspan="6" style="text-align:center; padding:24px;" class="txt-muted">Kịch bản này chưa có việc đủ điều kiện.</td></tr>`
                      : comparisons
                          .map((row) => {
                            let badge = `<span class="ab-pill ab-pill-xs pill-neutral">Giữ #${row.new_rank}</span>`;
                            if (row.newly_eligible) {
                              badge = `<span class="ab-pill ab-pill-xs pill-blue-soft">Mới đủ ĐK</span>`;
                            } else if (row.rank_delta > 0) {
                              badge = `<span class="ab-pill ab-pill-xs pill-green-soft">▲ Tăng +${row.rank_delta} (#${row.old_rank})</span>`;
                            } else if (row.rank_delta < 0) {
                              badge = `<span class="ab-pill ab-pill-xs pill-amber-soft">▼ Giảm ${Math.abs(row.rank_delta)} (#${row.old_rank})</span>`;
                            }
                            return `
                              <tr>
                                <td class="mono" style="font-weight:700;">#${row.new_rank}</td>
                                <td>${badge}</td>
                                <td>
                                  <div style="font-weight:600;"><span class="mono txt-muted" style="font-size:11px;">${escapeHtml(row.job_code)}</span> · ${escapeHtml(row.title)}</div>
                                  <div class="txt-muted" style="font-size:11px;">${escapeHtml(row.company_short)} · ${escapeHtml(row.office_name)} (${escapeHtml(row.work_mode)})</div>
                                </td>
                                <td class="num txt-muted">${fmtVi(row.distance_km, 1)} km</td>
                                <td class="num">
                                  <span class="txt-muted">${row.old_skill_score !== null ? fmtVi(row.old_skill_score, 1) + "%" : "—"}</span> →
                                  <strong class="txt-crimson">${fmtVi(row.new_skill_score, 1)}%</strong>
                                </td>
                                <td class="num">
                                  <span class="txt-muted">${row.old_c_star !== null ? fmtVi(row.old_c_star, 4) : "—"}</span> →
                                  <strong>${fmtVi(row.new_c_star, 4)}</strong>
                                </td>
                              </tr>
                            `;
                          })
                          .join("")
                  }
                </tbody>
              </table>
            </div>
          </section>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // SCREEN 6: CHI TIẾT TOÁN HỌC (APPLE BENTO — TO BE AUDITED IN STEP 5)
  // =========================================================================
  function renderMathPage() {
    if (!state.dssResult.ahp.is_consistent) return renderAhpWarning("Chi tiết toán học TOPSIS & SAW");
    const m = state.dssResult.topsis_matrices;
    const ahp = state.dssResult.ahp;
    const rows = m.inspector_rows || [];
    const codes = m.criteria_codes || ["C1", "C2", "C3", "C4"];
    const totalRanked = state.dssResult.total_ranked || rows.length;

    return `
      <div class="ab-page-head">
        <h1 class="ab-page-title">Chi tiết toán học TOPSIS &amp; SAW</h1>
        <span class="ab-pill pill-green-soft mono">
          CR = ${fmtVi(ahp.cr * 100, 1)}% · Hiển thị ${rows.length} / ${totalRanked} hàng
        </span>
      </div>

      <div class="ab-col-stack">
        <!-- 4 Criteria Formulas -->
        <div class="ab-formula-grid">
          <div class="ab-card ab-stagger" style="--stagger-i:0; padding:18px 20px;">
            <div class="ab-card-head" style="margin-bottom:6px;">
              <span style="font-size:12.5px; font-weight:700;">C1 · Kỹ năng (%)</span>
              <span class="ab-pill ab-pill-xs pill-green-soft">BENEFIT</span>
            </div>
            <div class="mono txt-muted" style="font-size:11.5px;">100 × Σw_có / Σw_yêu_cầu</div>
          </div>
          <div class="ab-card ab-stagger" style="--stagger-i:1; padding:18px 20px;">
            <div class="ab-card-head" style="margin-bottom:6px;">
              <span style="font-size:12.5px; font-weight:700;">C2 · Lương (tr)</span>
              <span class="ab-pill ab-pill-xs pill-green-soft">BENEFIT</span>
            </div>
            <div class="mono txt-muted" style="font-size:11.5px;">(salary_min + salary_max) / 2</div>
          </div>
          <div class="ab-card ab-stagger" style="--stagger-i:2; padding:18px 20px;">
            <div class="ab-card-head" style="margin-bottom:6px;">
              <span style="font-size:12.5px; font-weight:700;">C3 · Đi lại (km)</span>
              <span class="ab-pill ab-pill-xs pill-amber-soft">COST</span>
            </div>
            <div class="mono txt-muted" style="font-size:11.5px;">0 nếu Remote; Haversine×1,25</div>
          </div>
          <div class="ab-card ab-stagger" style="--stagger-i:3; padding:18px 20px;">
            <div class="ab-card-head" style="margin-bottom:6px;">
              <span style="font-size:12.5px; font-weight:700;">C4 · Hồ sơ (/10)</span>
              <span class="ab-pill ab-pill-xs pill-green-soft">BENEFIT</span>
            </div>
            <div class="mono txt-muted" style="font-size:11.5px;">0,2NN + 0,25KN + 0,15GPA + 0,4Ngành</div>
          </div>
        </div>

        <!-- Vectors Summary -->
        <section class="ab-card ab-stagger" style="--stagger-i:4; display:flex; flex-direction:column; gap:14px;">
          <div class="ab-card-head">
            <h2 class="ab-card-title">Tham số chuẩn hóa &amp; Phương án lý tưởng</h2>
            <span class="ab-page-sub">rᵢⱼ = xᵢⱼ / √Σxᵢⱼ² · vᵢⱼ = wⱼrᵢⱼ · C*ᵢ = Dᵢ⁻ / (Dᵢ⁺ + Dᵢ⁻)</span>
          </div>
          <div class="ab-table-wrap">
            <table class="ab-table ab-table-sticky-id">
              <thead>
                <tr>
                  <th>Vector</th>
                  ${codes.map((c, idx) => `<th class="num">${c} (${CRIT_META[c].short} · ${m.criteria_types[idx]})</th>`).join("")}
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td class="nowrap" style="font-weight:600;">Chuẩn cột Euclid ||X_j||</td>
                  ${m.column_norms.map((v) => `<td class="num">${fmtVi(v, 4)}</td>`).join("")}
                </tr>
                <tr>
                  <td class="nowrap" style="font-weight:600;">Trọng số AHP (W)</td>
                  ${m.weights.map((w, idx) => `<td class="num ${CRIT_META[codes[idx]].txt}" style="font-weight:700;">${fmtVi(w, 4)}</td>`).join("")}
                </tr>
                <tr>
                  <td class="nowrap txt-green" style="font-weight:600;">Lý tưởng tốt (A+)</td>
                  ${codes.map((_, i) => `<td class="num txt-green">${m.ideal_best[i] == null ? "—" : fmtVi(m.ideal_best[i], 6)}</td>`).join("")}
                </tr>
                <tr>
                  <td class="nowrap txt-crimson" style="font-weight:600;">Lý tưởng xấu (A−)</td>
                  ${codes.map((_, i) => `<td class="num txt-crimson">${m.ideal_worst[i] == null ? "—" : fmtVi(m.ideal_worst[i], 6)}</td>`).join("")}
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- Detailed X, R, V & Ranking Table -->
        <section class="ab-card ab-stagger" style="--stagger-i:5; display:flex; flex-direction:column; gap:14px;">
          <div class="ab-card-head">
            <h2 class="ab-card-title">Bảng ma trận X, R, V &amp; Xếp hạng đối chiếu</h2>
            <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
              <span class="ab-page-sub">Cuộn ngang để xem đầy đủ cột</span>
              <button id="btn-math-toggle-cols" type="button" class="ab-btn ab-btn-sm ab-btn-surface">
                ${state.mathExpandedCols ? "Thu gọn cột R, V" : "Hiện đầy đủ X, R, V"}
              </button>
            </div>
          </div>

          <div class="ab-table-wrap">
            <table class="ab-table ab-table-sticky-id">
              <thead>
                <tr>
                  <th>Hạng</th>
                  <th>Mã tin</th>
                  <th>Vị trí &amp; Văn phòng</th>
                  ${
                    state.mathExpandedCols
                      ? `${codes.map((c) => `<th class="num">${c}</th>`).join("")}${codes.map((c) => `<th class="num">r_${c}</th>`).join("")}${codes.map((c) => `<th class="num">v_${c}</th>`).join("")}`
                      : `<th class="num">X (C1..C4)</th>`
                  }
                  <th class="num">D+</th>
                  <th class="num">D−</th>
                  <th class="num">C* (TOPSIS)</th>
                  <th class="num">SAW</th>
                </tr>
              </thead>
              <tbody>
                ${
                  rows.length === 0
                    ? `<tr><td colspan="${state.mathExpandedCols ? 7 + 3 * codes.length : 8}" style="text-align:center; padding:24px;" class="txt-muted">Chưa có việc đủ điều kiện để lập ma trận TOPSIS.</td></tr>`
                    : rows
                        .map(
                          (r) => `
                          <tr>
                            <td class="mono nowrap ${r.rank === 1 ? "txt-crimson" : "txt-ink"}" style="font-weight:700;">#${r.rank}</td>
                            <td class="mono nowrap" style="font-weight:700;">${escapeHtml(r.job_code)}</td>
                            <td style="white-space:nowrap;">
                              <div style="font-weight:600;">${escapeHtml(r.title)}</div>
                              <div class="txt-muted" style="font-size:11px;">${escapeHtml(r.office_name)}</div>
                            </td>
                            ${
                              state.mathExpandedCols
                                ? `${r.raw.map((v) => `<td class="num">${fmtVi(v, 2)}</td>`).join("")}${r.normalized.map((v) => `<td class="num txt-muted">${fmtVi(v, 4)}</td>`).join("")}${r.weighted.map((v) => `<td class="num">${fmtVi(v, 4)}</td>`).join("")}`
                                : `<td class="num">[${r.raw.map((v) => fmtVi(v, 2)).join(" · ")}]</td>`
                            }
                            <td class="num txt-crimson">${fmtVi(r.d_plus, 4)}</td>
                            <td class="num txt-green">${fmtVi(r.d_minus, 4)}</td>
                            <td class="num ${r.rank === 1 ? "txt-crimson" : "txt-ink"}" style="font-weight:700;">${fmtVi(r.c_star, 4)}</td>
                            <td class="num">${fmtVi(r.saw_score, 3)} (#${r.saw_rank})</td>
                          </tr>
                        `
                        )
                        .join("")
                }
              </tbody>
            </table>
          </div>
        </section>
      </div>
    `;
  }

  // =========================================================================
  // FOCUS RESTORATION & SHEET LIFECYCLE
  // =========================================================================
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
      const group = element.closest(".ab-bottom-nav")
        ? ".ab-bottom-nav "
        : element.closest(".ab-topnav")
        ? ".ab-topnav "
        : "#main-content ";
      return `${group}${element.localName}[data-${key}="${CSS.escape(value)}"]`;
    }
    return null;
  }

  function showSheet(kind, opener, extraJobId = null) {
    state.closingSheet = false;
    state.openSheet = kind;
    state.sheetJobId = extraJobId;
    state.sheetOpener = controlSelector(opener);
    syncSheetPortal(true);
  }

  function unmountSheetImmediate() {
    const portal = document.getElementById("ab-sheet-portal");
    if (portal) portal.innerHTML = "";
    state.openSheet = null;
    state.closingSheet = false;
    state.sheetJobId = null;
    state.lastRenderedSheetKey = null;
  }

  function closeSheet() {
    if (state.closingSheet) return;
    const opener = state.sheetOpener;
    const dialog = document.getElementById("active-sheet");
    state.sheetOpener = null;

    const finalize = () => {
      if (dialog && dialog.open) {
        try {
          dialog.close();
        } catch {
          // ignore
        }
      }
      unmountSheetImmediate();
      if (opener) document.querySelector(opener)?.focus({ preventScroll: true });
    };

    if (!dialog || !dialog.open || prefersReducedMotion()) {
      finalize();
      return;
    }

    state.closingSheet = true;
    dialog.classList.add("is-closing");
    window.setTimeout(finalize, 165);
  }

  function updatePairwiseValue(row, col, value) {
    state.activeAhpPreset = null;
    state.ahpMatrix[row][col] = value;
    state.ahpMatrix[col][row] = 1 / value;
  }

  function updateAhpPreview(slider, row, col, value) {
    const criteria = state.dssResult.criteria;
    const summary = formatPairwiseSummary(
      value,
      `${criteria[row].code} (${criteria[row].short_name})`,
      `${criteria[col].code} (${criteria[col].short_name})`
    );
    slider.setAttribute("aria-valuetext", summary);
    const pairCard = slider.closest(".ahp-pair-item");
    if (pairCard) {
      const sumEl = pairCard.querySelector(".pairwise-summary");
      const valEl = pairCard.querySelector(".pair-ratio-val");
      if (sumEl) sumEl.textContent = summary;
      if (valEl) valEl.textContent = formatRatioShort(value);
    }

    const preview = window.DSSClientEngine.calculateAHP(state.ahpMatrix, criteria.map((item) => item.code));
    const template = document.createElement("template");
    template.innerHTML = renderAhpPage(preview);
    for (const name of ["summary", "matrix"]) {
      const selector = `[data-ahp-live="${name}"]`;
      const existing = document.querySelector(selector);
      const next = template.content.querySelector(selector);
      if (existing && next) existing.replaceWith(next);
    }
    const modeTag = document.getElementById("ahp-mode-tag");
    if (modeTag) modeTag.textContent = preview.is_consistent ? "Ma trận tùy chỉnh" : "Ma trận mâu thuẫn";
    document.querySelectorAll(".persona-bento-card.active").forEach((card) => {
      card.classList.remove("active");
      card.setAttribute("aria-pressed", "false");
    });
  }

  // =========================================================================
  // PERSISTENT SHELL, SLIDING NAV GLIDER & MODAL PORTAL
  // =========================================================================
  function getNavItems() {
    const res = state.dssResult;
    const stu = res.student;
    const fr = res.filter_report;
    const ahp = res.ahp;
    return [
      { id: "overview", icon: "grid", label: "Tổng quan", badge: "", badgeCls: "" },
      { id: "profile", icon: "person", label: "Hồ sơ", badge: `${(stu.skill_ids || []).length}`, badgeCls: "" },
      {
        id: "ahp",
        icon: "tune",
        label: "Trọng số",
        badge: !ahp.is_consistent ? "CR!" : "",
        badgeCls: !ahp.is_consistent ? "warn" : "",
      },
      { id: "jobs", icon: "work", label: "Gợi ý", badge: `${fr.eligible_count}`, badgeCls: "" },
      {
        id: "whatif",
        icon: "science",
        label: "What-If",
        badge: state.whatIfResult && state.whatIfResult.newly_eligible_count > 0 ? `+${state.whatIfResult.newly_eligible_count}` : "",
        badgeCls: "positive",
      },
      { id: "math", icon: "functions", label: "Toán học", badge: "", badgeCls: "" },
    ];
  }

  function positionNavGlider(animate = true) {
    const nav = document.querySelector(".ab-topnav");
    const glider = nav?.querySelector(".ab-nav-glider");
    const activeBtn = nav?.querySelector(".ab-topnav-btn.active");
    if (!nav || !glider || !activeBtn) return;

    const width = activeBtn.offsetWidth;
    const left = activeBtn.offsetLeft;
    if (width <= 0) return;

    if (!animate || prefersReducedMotion()) {
      glider.classList.add("no-anim");
    } else {
      glider.classList.remove("no-anim");
    }

    glider.style.width = `${width}px`;
    glider.style.transform = `translate3d(${left}px, 0, 0)`;
    glider.classList.add("ready");

    if (!animate) {
      requestAnimationFrame(() => glider.classList.remove("no-anim"));
    }
  }

  function ensureShellMounted(root) {
    if (state.shellMounted && document.getElementById("main-content")) return;
    const navItems = getNavItems();

    root.innerHTML = `
      <div class="ab-shell">
        <header class="ab-topbar">
          <div class="ab-topbar-inner">
            <button type="button" class="ab-brand" data-shell-page="overview" aria-label="Về trang Tổng quan HUST CareerDSS">
              <span class="ab-brand-mark" aria-hidden="true">H</span>
              <span class="ab-brand-name">CareerDSS</span>
            </button>

            <nav class="ab-topnav has-glider" aria-label="Điều hướng chính">
              <span class="ab-nav-glider" aria-hidden="true"></span>
              ${navItems
                .map(
                  (item) => `
                  <button
                    type="button"
                    class="ab-topnav-btn"
                    data-page="${item.id}"
                    data-shell-page="${item.id}"
                    aria-current="false"
                  >
                    <span>${item.label}</span>
                    <span class="ab-nav-count" data-nav-badge="${item.id}" style="display:none;"></span>
                  </button>
                `
                )
                .join("")}
            </nav>

            <div class="ab-top-actions">
              <select
                id="header-student-select"
                class="ab-profile-select profile-select-control"
                aria-label="Chọn hồ sơ sinh viên"
              ></select>

              <button
                type="button"
                id="btn-topbar-create"
                class="ab-icon-circle primary btn-create-profile"
                aria-label="Tạo hồ sơ mới"
                title="Tạo hồ sơ mới"
              >
                ${icon("add", "ab-icon-sm")}
              </button>

              <button
                type="button"
                id="btn-theme-toggle"
                class="ab-icon-circle subtle btn-theme-toggle"
                aria-label="Chuyển sang chế độ tối"
                title="Chuyển sang chế độ tối"
              >
                ${icon("moon", "ab-icon-sm")}
              </button>
            </div>
          </div>
        </header>

        <main id="main-content" class="ab-main"></main>

        <nav class="ab-bottom-nav" aria-label="Điều hướng nhanh">
          ${navItems
            .map(
              (item) => `
              <button
                type="button"
                class="ab-tab-btn"
                data-page="${item.id}"
                data-shell-page="${item.id}"
                aria-current="false"
              >
                ${icon(item.icon, "ab-icon-md")}
                <span>${item.label}</span>
              </button>
            `
            )
            .join("")}
        </nav>
      </div>
      <div id="ab-sheet-portal"></div>
    `;

    // Bind persistent shell events ONCE
    root.querySelectorAll("[data-shell-page]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-shell-page");
        if (target) navigateToPage(target);
      });
    });

    const profSelect = document.getElementById("header-student-select");
    profSelect.addEventListener("change", (e) => {
      const key = e.target.value;
      if (key === "new") return;
      const found = getAllAvailableProfiles().find((p) => p._key === key);
      if (found) applyProfileToState(found);
    });

    document.getElementById("btn-topbar-create").addEventListener("click", openEmptyCreateProfileForm);

    const themeBtn = document.getElementById("btn-theme-toggle");
    themeBtn.addEventListener("click", () => {
      syncFormInputsIntoState();
      applyTheme(state.theme === "dark" ? "light" : "dark");
      themeBtn.classList.remove("theme-pop");
      void themeBtn.offsetWidth;
      themeBtn.classList.add("theme-pop");
      renderApp();
    });

    // Delegated listeners on persistent <main id="main-content">
    const stage = document.getElementById("main-content");
    stage.addEventListener("change", (event) => {
      const select = event.target;
      if (select.matches(".saaty-select")) {
        updatePairwiseValue(Number(select.dataset.row), Number(select.dataset.col), Number(select.value));
        refreshDSS();
      }
    });

    stage.addEventListener("click", (event) => {
      const navBtn = event.target.closest(".btn-goto-page");
      if (navBtn && !navBtn.disabled) {
        const target = navBtn.getAttribute("data-page");
        if (navBtn.hasAttribute("data-ahp-apply")) {
          state.saveStatusMessage = "";
        }
        if (target) navigateToPage(target);
        return;
      }
      if (event.target.closest("#btn-dismiss-save-banner")) {
        state.saveStatusMessage = "";
        renderApp();
        return;
      }
      const accBtn = event.target.closest("#btn-toggle-ahp-norm");
      if (accBtn) {
        state.ahpNormOpen = !state.ahpNormOpen;
        accBtn.setAttribute("aria-expanded", String(state.ahpNormOpen));
        const panel = document.getElementById("ahp-norm-panel");
        if (panel) panel.classList.toggle("is-open", state.ahpNormOpen);
        return;
      }
      const fix = event.target.closest(".btn-fix-ahp");
      if (fix) {
        updatePairwiseValue(Number(fix.dataset.row), Number(fix.dataset.col), Number(fix.dataset.val));
        refreshDSS();
        return;
      }
      if (event.target.closest("#btn-balance-ahp")) {
        const { weights } = window.DSSClientEngine.calculateAHP(state.ahpMatrix);
        const maxRatio = Math.max(...weights) / Math.min(...weights);
        const scale = maxRatio > 9 ? Math.log(9) / Math.log(maxRatio) : 1;
        state.ahpMatrix = weights.map((left) => weights.map((right) => (left / right) ** scale));
        state.activeAhpPreset = null;
        refreshDSS();
      }
    });

    window.addEventListener("resize", () => positionNavGlider(false));
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(() => positionNavGlider(false));
    }
    state.shellMounted = true;
  }

  function updateShellChrome(animateGlider) {
    const navItems = getNavItems();
    const navMap = new Map(navItems.map((i) => [i.id, i]));

    document.querySelectorAll(".ab-topnav-btn, .ab-tab-btn").forEach((btn) => {
      const pageId = btn.getAttribute("data-page");
      const active = state.activePage === pageId;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-current", active ? "page" : "false");
    });

    document.querySelectorAll("[data-nav-badge]").forEach((badgeEl) => {
      const item = navMap.get(badgeEl.getAttribute("data-nav-badge"));
      if (item && item.badge) {
        badgeEl.textContent = item.badge;
        badgeEl.className = `ab-nav-count ${item.badgeCls}`;
        badgeEl.style.display = "";
      } else {
        badgeEl.textContent = "";
        badgeEl.style.display = "none";
      }
    });

    const allProfiles = getAllAvailableProfiles();
    const userProfiles = allProfiles.filter((p) => Number(p.is_sample) === 0);
    const sampleProfiles = allProfiles.filter((p) => Number(p.is_sample) === 1);
    const sampleIndexMap = new Map(sampleProfiles.map((p, idx) => [p._key, idx + 1]));
    const profileOptions = (profiles) =>
      profiles
        .map(
          (profile) => `
          <option value="${escapeHtml(profile._key)}" ${profile._key === state.selectedProfileKey ? "selected" : ""}>
            ${escapeHtml(getShortProfileLabel(profile, sampleIndexMap))}
          </option>
        `
        )
        .join("");

    const profSelect = document.getElementById("header-student-select");
    if (profSelect) {
      profSelect.disabled = state.savingProfile;
      profSelect.innerHTML = `
        ${state.isCreatingNew ? '<option value="new" selected>Bản nháp mới</option>' : ""}
        ${userProfiles.length ? `<optgroup label="Hồ sơ của bạn">${profileOptions(userProfiles)}</optgroup>` : ""}
        <optgroup label="Hồ sơ mẫu">${profileOptions(sampleProfiles)}</optgroup>
      `;
    }

    const createBtn = document.getElementById("btn-topbar-create");
    if (createBtn) createBtn.disabled = state.savingProfile;

    const themeBtn = document.getElementById("btn-theme-toggle");
    if (themeBtn) {
      const label = state.theme === "dark" ? "Chuyển sang chế độ sáng" : "Chuyển sang chế độ tối";
      themeBtn.setAttribute("aria-label", label);
      themeBtn.setAttribute("title", label);
      themeBtn.innerHTML = icon(state.theme === "dark" ? "sun" : "moon", "ab-icon-sm");
    }

    positionNavGlider(animateGlider);
  }

  function syncSheetPortal(forceMount = false) {
    const portal = document.getElementById("ab-sheet-portal");
    if (!portal) return;

    if (!state.openSheet) {
      if (portal.innerHTML) portal.innerHTML = "";
      state.lastRenderedSheetKey = null;
      return;
    }

    const sheetKey = `${state.openSheet}:${state.sheetJobId || state.selectedJobId || ""}:${state.theme}`;
    if (!forceMount && state.lastRenderedSheetKey === sheetKey && document.getElementById("active-sheet")?.open) {
      return;
    }

    portal.innerHTML = renderActiveSheet();
    state.lastRenderedSheetKey = sheetKey;

    const dialog = document.getElementById("active-sheet");
    if (!dialog) return;

    dialog.querySelectorAll("[data-sheet-close]").forEach((btn) => {
      btn.addEventListener("click", closeSheet);
    });
    dialog.querySelectorAll(".btn-modal-goto").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-page");
        unmountSheetImmediate();
        state.sheetOpener = null;
        if (target) navigateToPage(target);
      });
    });
    dialog.querySelectorAll(".btn-modal-open-job").forEach((btn) => {
      btn.addEventListener("click", () => {
        const jid = Number(btn.getAttribute("data-job-id"));
        state.selectedJobId = jid;
        unmountSheetImmediate();
        state.sheetOpener = null;
        navigateToPage("jobs");
        if (window.matchMedia("(max-width: 1179px)").matches) {
          showSheet("job", null);
        }
      });
    });
    dialog.addEventListener("cancel", (event) => {
      event.preventDefault();
      closeSheet();
    });
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) closeSheet();
    });
    dialog.showModal();
  }

  // =========================================================================
  // MAIN RENDER PIPELINE
  // =========================================================================
  function renderApp() {
    const root = document.getElementById("dss-app-root");
    if (!root || !state.dssResult) return;

    const wasMounted = state.shellMounted && Boolean(document.getElementById("main-content"));
    ensureShellMounted(root);

    let stageHtml = "";
    if (state.activePage === "overview") stageHtml = renderOverviewPage();
    else if (state.activePage === "profile") stageHtml = renderProfilePage();
    else if (state.activePage === "ahp") stageHtml = renderAhpPage();
    else if (state.activePage === "jobs") stageHtml = renderJobsPage();
    else if (state.activePage === "whatif") stageHtml = renderWhatIfPage();
    else if (state.activePage === "math") stageHtml = renderMathPage();

    const focusTarget = controlSelector(document.activeElement);
    const routeChanged = state.lastRenderedPage !== state.activePage;
    state.lastRenderedPage = state.activePage;
    root.dataset.page = state.activePage;

    updateShellChrome(wasMounted);

    const stage = document.getElementById("main-content");
    if (state.pageEnterTimer) {
      window.clearTimeout(state.pageEnterTimer);
      state.pageEnterTimer = null;
    }
    stage.classList.remove("page-enter");
    stage.innerHTML = stageHtml;
    if (routeChanged) {
      void stage.offsetWidth;
      stage.classList.add("page-enter");
      state.pageEnterTimer = window.setTimeout(() => {
        stage.classList.remove("page-enter");
        state.pageEnterTimer = null;
      }, 560);
    }

    bindStageEvents();
    syncSheetPortal(false);

    if (!state.openSheet && focusTarget) {
      root.querySelector(focusTarget)?.focus({ preventScroll: true });
    }
  }

  // =========================================================================
  // STAGE EVENT BINDINGS
  // =========================================================================
  function bindStageEvents() {
    // Overview Events
    const cardOvProfile = document.getElementById("card-overview-profile");
    if (cardOvProfile) {
      cardOvProfile.addEventListener("click", () => showSheet("overview-profile", cardOvProfile));
    }

    const cardOvRejected = document.getElementById("card-overview-rejected");
    if (cardOvRejected) {
      cardOvRejected.addEventListener("click", () => showSheet("rejected", cardOvRejected));
    }

    document.querySelectorAll(".btn-overview-job").forEach((btn) => {
      btn.addEventListener("click", () => {
        const jid = Number(btn.getAttribute("data-job-id"));
        showSheet("overview-job", btn, jid);
      });
    });

    const ovWhatIfToggle = document.getElementById("ov-whatif-toggle");
    if (ovWhatIfToggle) {
      ovWhatIfToggle.addEventListener("click", () => {
        state.overviewQuickWhatIf = !state.overviewQuickWhatIf;
        renderApp();
      });
    }

    // Profile Page Events
    const inpName = document.getElementById("inp-student-name");
    if (inpName) {
      inpName.addEventListener("input", () => {
        if (state.nameValidationError && inpName.value.trim()) {
          state.nameValidationError = "";
          inpName.classList.remove("is-error");
          const errEl = inpName.parentElement?.querySelector(".ab-field-error");
          if (errEl) errEl.remove();
        }
      });
    }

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
        if (el) el.setSelectionRange(selectionStart, selectionEnd);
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
        const valEl = document.getElementById("min-sal-value");
        if (valEl) valEl.textContent = `${fmtVi(e.target.value, 1)} triệu`;
      });
      inpMinSal.addEventListener("change", () => {
        syncFormInputsIntoState();
        refreshDSS();
      });
    }

    const inpMaxRad = document.getElementById("inp-max-rad");
    if (inpMaxRad) {
      inpMaxRad.addEventListener("input", (e) => {
        state.constraints.max_radius_km = Number(e.target.value);
        const valEl = document.getElementById("max-rad-value");
        if (valEl) valEl.textContent = `${fmtVi(e.target.value, 0, 1)} km`;
      });
      inpMaxRad.addEventListener("change", () => {
        syncFormInputsIntoState();
        refreshDSS();
      });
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

    const btnProfileSoft = document.getElementById("btn-profile-soft-toggle");
    if (btnProfileSoft) {
      btnProfileSoft.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.constraints.allow_soft_mismatch = !state.constraints.allow_soft_mismatch;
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
        navigateToPage("ahp");
      });
    }

    const selSkillCat = document.getElementById("sel-skill-cat");
    if (selSkillCat) {
      selSkillCat.addEventListener("change", (e) => {
        syncFormInputsIntoState();
        state.activeSkillCategory = e.target.value;
        renderApp();
      });
    }

    const btnResetSkillFilter = document.getElementById("btn-reset-skill-filter");
    if (btnResetSkillFilter) {
      btnResetSkillFilter.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.activeSkillCategory = "ALL";
        state.skillSearchText = "";
        renderApp();
      });
    }

    const inpSkillSearch = document.getElementById("inp-skill-search");
    if (inpSkillSearch) {
      inpSkillSearch.addEventListener("input", (e) => {
        if (e.isComposing) return;
        syncFormInputsIntoState();
        state.skillSearchText = e.target.value;
        const { selectionStart, selectionEnd } = e.target;
        renderApp();
        const el = document.getElementById("inp-skill-search");
        if (el) el.setSelectionRange(selectionStart, selectionEnd);
      });
    }

    const btnClearSkills = document.getElementById("btn-clear-skills");
    if (btnClearSkills) {
      btnClearSkills.addEventListener("click", () => {
        syncFormInputsIntoState();
        if ((state.student.skill_ids || []).length > 0) {
          state.lastClearedSkillIds = [...state.student.skill_ids];
          state.student.skill_ids = [];
          refreshDSS();
        }
      });
    }

    const btnUndoClear = document.getElementById("btn-undo-clear-skills");
    if (btnUndoClear) {
      btnUndoClear.addEventListener("click", () => {
        syncFormInputsIntoState();
        if (Array.isArray(state.lastClearedSkillIds)) {
          state.student.skill_ids = [...state.lastClearedSkillIds];
          state.lastClearedSkillIds = null;
          refreshDSS();
        }
      });
    }

    document.querySelectorAll(".ab-skill-chip[data-skill-id]").forEach((pill) => {
      pill.addEventListener("click", () => {
        syncFormInputsIntoState();
        state.lastClearedSkillIds = null;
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

    const btnIncon = document.getElementById("btn-test-inconsistent");
    if (btnIncon) {
      btnIncon.addEventListener("click", () => {
        updatePairwiseValue(0, 1, 7);
        updatePairwiseValue(1, 2, 6);
        updatePairwiseValue(0, 2, 1 / 5);
        refreshDSS();
      });
    }

    // Jobs Page Events
    const btnJobsExt = document.getElementById("btn-jobs-ext-toggle");
    if (btnJobsExt) {
      btnJobsExt.addEventListener("click", () => {
        state.constraints.allow_soft_mismatch = !state.constraints.allow_soft_mismatch;
        refreshDSS();
      });
    }

    const btnOpenRej = document.getElementById("btn-open-rejected-sheet");
    if (btnOpenRej) {
      btnOpenRej.addEventListener("click", () => showSheet("rejected", btnOpenRej));
    }

    document.querySelectorAll(".ab-job-card").forEach((card) => {
      card.addEventListener("click", () => {
        const jid = Number(card.getAttribute("data-job-id"));
        state.selectedJobId = jid;
        if (window.matchMedia("(max-width: 1179px)").matches) {
          showSheet("job", card);
          return;
        }
        // Smooth in-place Desktop Split-View Inspector crossfade (zero list rerender / zero scroll jump)
        document.querySelectorAll(".ab-job-card").forEach((el) => {
          const isSel = Number(el.getAttribute("data-job-id")) === jid;
          el.classList.toggle("selected", isSel);
          el.setAttribute("aria-current", isSel ? "true" : "false");
        });
        const insp = document.querySelector(".ab-desktop-inspector");
        const jobs = state.dssResult.ranked_jobs || [];
        const selectedJob = jobs.find((j) => j.id === jid);
        if (insp && selectedJob) {
          insp.innerHTML = `<div class="ab-insp-shell ab-insp-swap">${renderJobInspector(selectedJob, jobs[0])}</div>`;
        }
      });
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

    const inpWifEng = document.getElementById("inp-whatif-eng");
    if (inpWifEng) {
      inpWifEng.addEventListener("input", (e) => {
        state.whatIfEnglishTier = Number(e.target.value);
        const valEl = document.getElementById("whatif-eng-value");
        if (valEl) valEl.textContent = getEnglishShort(state.whatIfEnglishTier);
      });
      inpWifEng.addEventListener("change", () => {
        recomputeWhatIf();
        renderApp();
      });
    }

    const inpWifExp = document.getElementById("inp-whatif-exp");
    if (inpWifExp) {
      inpWifExp.addEventListener("input", (e) => {
        state.whatIfInternMonths = Number(e.target.value);
        const valEl = document.getElementById("whatif-exp-value");
        if (valEl) valEl.textContent = `${e.target.value} tháng`;
      });
      inpWifExp.addEventListener("change", () => {
        recomputeWhatIf();
        renderApp();
      });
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

    // Math Page Events
    const btnMathCols = document.getElementById("btn-math-toggle-cols");
    if (btnMathCols) {
      btnMathCols.addEventListener("click", () => {
        state.mathExpandedCols = !state.mathExpandedCols;
        renderApp();
      });
    }
  }

  document.addEventListener("DOMContentLoaded", checkBackendAndInit);
})();
