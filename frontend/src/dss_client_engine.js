/**
 * Bộ xử lý Mô hình Toán học HUST CareerDSS v2.0 (JavaScript Engine)
 * Đồng bộ 100% công thức, quy tắc lọc, kiểm định AHP 4x4, TOPSIS, SAW và What-If với backend/services/dss_engine.py.
 * Chạy được cả trên Trình duyệt (window.DSSClientEngine) và trên Node.js (module.exports) để kiểm thử đối khớp tự động.
 */

(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.DSSClientEngine = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  const EARTH_RADIUS_KM = 6371.0;
  const ROAD_FACTOR = 1.25;

  const SAATY_RI_TABLE = {
    1: 0.0,
    2: 0.0,
    3: 0.58,
    4: 0.9,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
  };

  const REJECTION_REASON_LABELS = {
    over_50km_not_remote: "Văn phòng cách > 50 km nhưng không phải việc Remote",
    exceeds_user_radius: "Vượt quá bán kính di chuyển đã chọn (<= 50 km)",
    work_mode_mismatch: "Không khớp hình thức làm việc mong muốn",
    level_mismatch: "Không khớp cấp độ vị trí tuyển dụng",
    below_min_salary: "Mức lương tối đa thấp hơn kỳ vọng của sinh viên",
    missing_mandatory_skills: "Chưa tích đủ 100% kỹ năng bắt buộc của tin",
    below_min_gpa: "GPA của sinh viên thấp hơn mức tối thiểu yêu cầu",
    below_min_english: "Trình độ Ngoại ngữ thấp hơn bậc tối thiểu yêu cầu",
    below_min_experience: "Số tháng Kinh nghiệm thấp hơn mức tối thiểu yêu cầu",
  };

  function round(val, digits = 4) {
    const v = Number(val);
    if (!Number.isFinite(v)) return 0;
    const f = Math.pow(10, digits);
    if (v >= 0) return Math.floor(v * f + 0.5 + 1e-12) / f;
    return -Math.floor(-v * f + 0.5 + 1e-12) / f;
  }

  function haversineRoadKm(lat1, lng1, lat2, lng2) {
    const toRad = (deg) => (Number(deg) * Math.PI) / 180.0;
    const phi1 = toRad(lat1);
    const phi2 = toRad(lat2);
    const dPhi = toRad(Number(lat2) - Number(lat1));
    const dLambda = toRad(Number(lng2) - Number(lng1));

    let a =
      Math.pow(Math.sin(dPhi / 2.0), 2) +
      Math.cos(phi1) * Math.cos(phi2) * Math.pow(Math.sin(dLambda / 2.0), 2);
    a = Math.min(1.0, Math.max(0.0, a));
    const c = 2.0 * Math.atan2(Math.sqrt(a), Math.sqrt(1.0 - a));
    return EARTH_RADIUS_KM * c * ROAD_FACTOR;
  }

  function calculateAHP(matrixInput, criteriaCodes = ["C1", "C2", "C3", "C4"]) {
    const n = matrixInput.length;
    const A = matrixInput.map((row) => row.map((v) => Number(v)));

    for (let i = 0; i < n; i++) {
      A[i][i] = 1.0;
      for (let j = i + 1; j < n; j++) {
        const val = Math.max(1 / 9, Math.min(9.0, Number(A[i][j]) || 1.0));
        A[i][j] = val;
        A[j][i] = 1.0 / val;
      }
    }

    const colSums = Array(n).fill(0);
    for (let j = 0; j < n; j++) {
      for (let i = 0; i < n; i++) {
        colSums[j] += A[i][j];
      }
    }

    const normalizedMatrix = A.map((row) =>
      row.map((val, j) => (colSums[j] > 0 ? val / colSums[j] : 1 / n))
    );

    let weights = normalizedMatrix.map((row) => row.reduce((a, b) => a + b, 0) / n);
    const wSum = weights.reduce((a, b) => a + b, 0);
    weights = weights.map((w) => (wSum > 0 ? w / wSum : 1 / n));

    const weightedSumVector = A.map((row) =>
      row.reduce((sum, aij, j) => sum + aij * weights[j], 0)
    );
    const consistencyVector = weightedSumVector.map((ws, i) =>
      weights[i] > 0 ? ws / weights[i] : n
    );
    const lambdaMax = consistencyVector.reduce((a, b) => a + b, 0) / n;
    let ci = n > 1 ? (lambdaMax - n) / (n - 1) : 0.0;
    const ri = SAATY_RI_TABLE[n] !== undefined ? SAATY_RI_TABLE[n] : 0.9;
    let cr = ri > 0 ? ci / ri : 0.0;
    ci = Math.max(0.0, ci);
    cr = Math.max(0.0, cr);
    const isConsistent = cr < 0.1;

    const inconsistencyHints = [];
    for (let i = 0; i < n; i++) {
      for (let j = i + 1; j < n; j++) {
        const idealRatio = weights[j] > 0 ? weights[i] / weights[j] : 1.0;
        const actualRatio = A[i][j];
        const relError = Math.abs(Math.log(actualRatio) - Math.log(idealRatio));
        if (relError > 0.35) {
          const suggestedVal = round(Math.max(1 / 9, Math.min(9.0, idealRatio)), 2);
          inconsistencyHints.push({
            pair: `${criteriaCodes[i]} vs ${criteriaCodes[j]}`,
            row_index: i,
            col_index: j,
            current_value: round(actualRatio, 4),
            suggested_value: suggestedVal,
            deviation_score: round(relError, 4),
            message: `Cặp (${criteriaCodes[i]}, ${criteriaCodes[j]}) đang đặt ${actualRatio.toFixed(
              2
            )}, nên chỉnh gần ${suggestedVal} (tỷ lệ trọng số ${criteriaCodes[i]}/${
              criteriaCodes[j]
            }) để giảm CR < 0,10.`,
          });
        }
      }
    }
    inconsistencyHints.sort((a, b) => b.deviation_score - a.deviation_score);

    const weightsMap = {};
    criteriaCodes.forEach((c, idx) => {
      weightsMap[c] = round(weights[idx], 4);
    });

    return {
      n,
      criteria_codes: criteriaCodes,
      pairwise_matrix: A.map((r) => r.map((v) => round(v, 6))),
      column_sums: colSums.map((v) => round(v, 6)),
      normalized_matrix: normalizedMatrix.map((r) => r.map((v) => round(v, 6))),
      weights: weights,
      weights_display: weights.map((w) => round(w, 4)),
      weights_map: weightsMap,
      weighted_sum_vector: weightedSumVector.map((v) => round(v, 6)),
      consistency_vector: consistencyVector.map((v) => round(v, 6)),
      lambda_max: round(lambdaMax, 6),
      ci: round(ci, 6),
      ri: round(ri, 4),
      cr: round(cr, 6),
      is_consistent: isConsistent,
      inconsistency_hints: inconsistencyHints.slice(0, 3),
    };
  }

  function computeMajorScore(studentMajorCode, studentDomainGroup, jobField, targetMajorCode) {
    if (jobField === "IT") {
      if (studentDomainGroup === "IT_HUST") return 10.0;
      if (studentDomainGroup === "AUTOMATION") return 8.0;
      return 4.0;
    } else if (jobField === "AUTOMATION") {
      if (studentDomainGroup === "AUTOMATION") return 10.0;
      if (studentDomainGroup === "IT_HUST") return 8.0;
      return 4.0;
    } else {
      if (targetMajorCode && studentMajorCode === targetMajorCode) return 10.0;
      return 4.0;
    }
  }

  function evaluateJobForStudent(student, studentSkillSet, job, distanceKm) {
    const jobSkills = job.required_skills || [];
    let totalWeight = 0.0;
    let earnedWeight = 0.0;
    let mandatoryMissingCount = 0;

    const matchedSkills = [];
    const missingSkills = [];

    for (const js of jobSkills) {
      const sId = Number(js.skill_id);
      const w = Number(js.weight);
      const isMand = Number(js.is_mandatory) === 1;
      const hasSkill = studentSkillSet.has(sId);

      totalWeight += w;
      const itemInfo = {
        skill_id: sId,
        skill_name: js.skill_name,
        category: js.skill_category,
        weight: w,
        is_mandatory: isMand,
        has_skill: hasSkill,
      };
      if (hasSkill) {
        earnedWeight += w;
        matchedSkills.push(itemInfo);
      } else {
        if (isMand) mandatoryMissingCount += 1;
        missingSkills.push(itemInfo);
      }
    }

    const c1Raw =
      jobSkills.length === 0 || totalWeight <= 0.0 ? 100.0 : 100.0 * (earnedWeight / totalWeight);
    const c2Raw = (Number(job.salary_min) + Number(job.salary_max)) / 2.0;
    const c3Raw = job.work_mode === "Remote" ? 0.0 : Number(distanceKm);

    const stuEng = Number(student.english_tier !== undefined ? student.english_tier : 3);
    const reqEng = Number(job.min_english_tier !== undefined ? job.min_english_tier : 3);
    const engScore =
      stuEng >= reqEng
        ? Math.min(10.0, 8.0 + 1.0 * (stuEng - reqEng))
        : Math.max(2.0, 8.0 - 2.5 * (reqEng - stuEng));

    const stuExp = Number(student.internship_months !== undefined ? student.internship_months : 0);
    const reqExp = Number(job.min_exp_months !== undefined ? job.min_exp_months : 0);
    const expScore =
      stuExp >= reqExp
        ? Math.min(10.0, 8.0 + 0.25 * (stuExp - reqExp))
        : Math.max(2.0, 8.0 - 1.0 * (reqExp - stuExp));

    const stuGpa = Number(student.gpa !== undefined ? student.gpa : 3.0);
    const reqGpa = Number(job.min_gpa !== undefined ? job.min_gpa : 2.5);
    const gpaScore =
      stuGpa >= reqGpa
        ? Math.min(10.0, 8.0 + 2.5 * (stuGpa - reqGpa))
        : Math.max(2.0, 8.0 - 6.0 * (reqGpa - stuGpa));

    const majorScore = computeMajorScore(
      String(student.major_code || "IT1"),
      String(student.domain_group || "IT_HUST"),
      String(job.job_field || "IT"),
      job.target_major_code
    );

    const c4Raw = 0.2 * engScore + 0.25 * expScore + 0.15 * gpaScore + 0.4 * majorScore;

    return {
      criteria_raw: {
        C1: c1Raw,
        C2: c2Raw,
        C3: c3Raw,
        C4: c4Raw,
      },
      criteria_values: {
        C1: round(c1Raw, 2),
        C2: round(c2Raw, 2),
        C3: round(c3Raw, 2),
        C4: round(c4Raw, 2),
      },
      distance_info: {
        office_distance_km_exact: distanceKm,
        office_distance_km_display: round(distanceKm, 2),
        commute_cost_km: round(c3Raw, 2),
        is_over_50km: Boolean(distanceKm > 50.0),
      },
      skill_analysis: {
        matched_count: matchedSkills.length,
        missing_count: missingSkills.length,
        total_required: jobSkills.length,
        earned_weight: round(earnedWeight, 2),
        total_weight: round(totalWeight, 2),
        mandatory_missing_count: mandatoryMissingCount,
        matched_skills: matchedSkills,
        missing_skills: missingSkills,
      },
      profile_breakdown: {
        english_score: round(engScore, 2),
        experience_score: round(expScore, 2),
        gpa_score: round(gpaScore, 2),
        major_score: round(majorScore, 2),
        formula_text: `0.20×${engScore.toFixed(2)} + 0.25×${expScore.toFixed(
          2
        )} + 0.15×${gpaScore.toFixed(2)} + 0.40×${majorScore.toFixed(2)} = ${c4Raw.toFixed(2)}`,
      },
    };
  }

  function buildDecisionExplanation(jobItem) {
    const cv = jobItem.evaluation.criteria_values;
    const dist = jobItem.evaluation.distance_info;
    const sa = jobItem.evaluation.skill_analysis;
    const pb = jobItem.evaluation.profile_breakdown;

    const strengths = [];
    const notes = [...(jobItem.soft_warnings || [])];

    if (sa.total_required === 0) {
      strengths.push("Tin thực tập/tân binh không yêu cầu kỹ năng cứng đầu vào (C1 = 100 điểm).");
    } else if (cv.C1 >= 85.0) {
      strengths.push(
        `Đáp ứng rất tốt kỹ năng (${cv.C1}% — khớp ${sa.matched_count}/${sa.total_required} kỹ năng).`
      );
    } else {
      strengths.push(
        `Đã có đầy đủ kỹ năng bắt buộc (C1 = ${cv.C1}%, khớp ${sa.matched_count}/${sa.total_required} kỹ năng).`
      );
    }

    strengths.push(
      `Mức lương trung bình vị trí C2 = ${cv.C2} triệu/tháng (dải ${jobItem.salary_min}–${jobItem.salary_max} triệu).`
    );

    if (jobItem.work_mode === "Remote") {
      strengths.push(
        `Làm việc Remote (chi phí đi lại C3 = 0 km; khoảng cách tới ${jobItem.office_name}: ${dist.office_distance_km_display} km - Ước tính).`
      );
    } else {
      strengths.push(
        `Khoảng cách một chiều tới ${jobItem.office_name}: ${dist.office_distance_km_display} km - Ước tính (${jobItem.work_mode}).`
      );
    }

    strengths.push(
      `Điểm Hồ sơ C4 = ${cv.C4}/10 (Ngành: ${pb.major_score}/10, KN: ${pb.experience_score}/10, NN: ${pb.english_score}/10, GPA: ${pb.gpa_score}/10).`
    );

    if (sa.missing_count > 0) {
      const optNames = sa.missing_skills.map((s) => s.skill_name);
      notes.push(`Có thể học thêm kỹ năng ưu tiên để đạt 100 điểm C1: ${optNames.join(", ")}.`);
    }

    return { strengths, warnings: notes };
  }

  function compareDeterministic(scoreA, rawA, codeA, scoreB, rawB, codeB) {
    const ds = round(scoreB, 9) - round(scoreA, 9);
    if (ds !== 0) return ds;
    const d1 = round(rawB.C1, 6) - round(rawA.C1, 6);
    if (d1 !== 0) return d1;
    const d2 = round(rawB.C2, 6) - round(rawA.C2, 6);
    if (d2 !== 0) return d2;
    const d3 = round(rawA.C3, 6) - round(rawB.C3, 6); // C3 là COST -> nhỏ hơn xếp trên
    if (d3 !== 0) return d3;
    const d4 = round(rawB.C4, 6) - round(rawA.C4, 6);
    if (d4 !== 0) return d4;
    return String(codeA).localeCompare(String(codeB));
  }

  function runTOPSISAndSAW(eligibleJobs, weights, criteriaTypes, criteriaCodes) {
    const m = eligibleJobs.length;
    const n = criteriaCodes.length;
    const wSum = weights.reduce((a, b) => a + Number(b), 0);
    const W = wSum > 0 ? weights.map((w) => Number(w) / wSum) : Array(n).fill(1 / n);

    if (m === 0) {
      return {
        ranked_jobs: [],
        matrices: {
          criteria_codes: criteriaCodes,
          criteria_types: criteriaTypes,
          weights: W.map((w) => round(w, 6)),
          column_norms: Array(n).fill(0),
          ideal_best: Array(n).fill(0),
          ideal_worst: Array(n).fill(0),
          inspector_rows: [],
        },
      };
    }

    const X = eligibleJobs.map((item) =>
      criteriaCodes.map((code) => Number(item.evaluation.criteria_raw[code]))
    );

    const colNorms = Array(n).fill(0);
    for (let j = 0; j < n; j++) {
      let sq = 0;
      for (let i = 0; i < m; i++) sq += X[i][j] * X[i][j];
      colNorms[j] = Math.sqrt(sq);
    }

    const R = X.map((row) =>
      row.map((val, j) => (colNorms[j] > 0.0 ? val / colNorms[j] : 0.0))
    );
    const V = R.map((row) => row.map((rVal, j) => rVal * W[j]));

    const idealBest = Array(n).fill(0);
    const idealWorst = Array(n).fill(0);
    for (let j = 0; j < n; j++) {
      const colVals = V.map((r) => r[j]);
      if (criteriaTypes[j] === "BENEFIT") {
        idealBest[j] = Math.max(...colVals);
        idealWorst[j] = Math.min(...colVals);
      } else {
        idealBest[j] = Math.min(...colVals);
        idealWorst[j] = Math.max(...colVals);
      }
    }

    const dPlus = V.map((row) =>
      Math.sqrt(row.reduce((acc, v, j) => acc + Math.pow(v - idealBest[j], 2), 0))
    );
    const dMinus = V.map((row) =>
      Math.sqrt(row.reduce((acc, v, j) => acc + Math.pow(v - idealWorst[j], 2), 0))
    );
    const cStar = dPlus.map((dp, i) => {
      const denom = dp + dMinus[i];
      return denom > 1e-15 ? dMinus[i] / denom : 1.0;
    });

    const sawScores = Array(m).fill(0);
    for (let j = 0; j < n; j++) {
      const colVals = X.map((r) => r[j]);
      const cMin = Math.min(...colVals);
      const cMax = Math.max(...colVals);
      for (let i = 0; i < m; i++) {
        let norm = 1.0;
        if (cMax - cMin > 1e-15) {
          norm =
            criteriaTypes[j] === "BENEFIT"
              ? (X[i][j] - cMin) / (cMax - cMin)
              : (cMax - X[i][j]) / (cMax - cMin);
        }
        sawScores[i] += W[j] * norm;
      }
    }

    const sawIndices = Array.from({ length: m }, (_, idx) => idx);
    sawIndices.sort((idxA, idxB) =>
      compareDeterministic(
        sawScores[idxA],
        eligibleJobs[idxA].evaluation.criteria_raw,
        eligibleJobs[idxA].job_code,
        sawScores[idxB],
        eligibleJobs[idxB].evaluation.criteria_raw,
        eligibleJobs[idxB].job_code
      )
    );
    const sawRankMap = {};
    sawIndices.forEach((jobIdx, rk) => {
      sawRankMap[jobIdx] = rk + 1;
    });

    const enriched = eligibleJobs.map((item, i) => {
      const copy = Object.assign({}, item);
      copy.topsis = {
        d_plus: round(dPlus[i], 6),
        d_minus: round(dMinus[i], 6),
        c_star: round(cStar[i], 6),
        match_percentage: round(cStar[i] * 100.0, 2),
        saw_score: round(sawScores[i], 6),
        saw_rank: sawRankMap[i],
        raw_vector: X[i].map((v) => round(v, 4)),
        normalized_vector: R[i].map((v) => round(v, 6)),
        weighted_vector: V[i].map((v) => round(v, 6)),
      };
      return copy;
    });

    enriched.sort((a, b) =>
      compareDeterministic(
        a.topsis.c_star,
        a.evaluation.criteria_raw,
        a.job_code,
        b.topsis.c_star,
        b.evaluation.criteria_raw,
        b.job_code
      )
    );

    enriched.forEach((item, idx) => {
      item.topsis.rank = idx + 1;
      item.decision_explanation = buildDecisionExplanation(item);
    });

    const inspectorRows = enriched.slice(0, 20).map((item) => ({
      job_id: item.id,
      job_code: item.job_code,
      title: item.title,
      company_short: item.company_short,
      office_name: item.office_name,
      work_mode: item.work_mode,
      rank: item.topsis.rank,
      saw_rank: item.topsis.saw_rank,
      raw: item.topsis.raw_vector,
      normalized: item.topsis.normalized_vector,
      weighted: item.topsis.weighted_vector,
      d_plus: item.topsis.d_plus,
      d_minus: item.topsis.d_minus,
      c_star: item.topsis.c_star,
      saw_score: item.topsis.saw_score,
    }));

    return {
      ranked_jobs: enriched,
      matrices: {
        criteria_codes: criteriaCodes,
        criteria_types: criteriaTypes,
        weights: W.map((w) => round(w, 6)),
        column_norms: colNorms.map((cn) => round(cn, 6)),
        ideal_best: idealBest.map((v) => round(v, 6)),
        ideal_worst: idealWorst.map((v) => round(v, 6)),
        inspector_rows: inspectorRows,
      },
    };
  }

  function resolveStudentLocal(snapshot, payload) {
    let student = payload.student;
    if (!student && payload.student_id) {
      student = (snapshot.student_profiles || []).find(
        (s) => Number(s.id) === Number(payload.student_id)
      );
    }
    if (!student) student = snapshot.student_profiles[0];
    student = Object.assign({}, student);

    const majorInfo =
      snapshot.majors.find((m) => m.code === student.major_code) || snapshot.majors[0];
    student.major_code = majorInfo.code;
    student.major_name = majorInfo.name;
    student.domain_group = majorInfo.domain_group;
    student.school_faculty = majorInfo.school_faculty;

    const wardInfo =
      snapshot.wards.find((w) => w.code === student.ward_code) ||
      snapshot.wards.find((w) => w.code === "HN_KIM_LIEN") ||
      snapshot.wards[0];
    const provInfo =
      snapshot.provinces.find((p) => p.code === wardInfo.province_code) || snapshot.provinces[0];

    student.ward_code = wardInfo.code;
    student.ward_name = wardInfo.name;
    student.province_code = provInfo.code;
    student.province_name = provInfo.name;

    const street = String(student.street_address || "").trim();
    student.full_address = street
      ? `${street}, ${wardInfo.name}, ${provInfo.name}`
      : `${wardInfo.name}, ${provInfo.name}`;

    const skillSet = new Set();
    if (Array.isArray(student.skill_ids)) {
      student.skill_ids.forEach((sid) => skillSet.add(Number(sid)));
    } else if (Array.isArray(student.skills)) {
      student.skills.forEach((sk) => {
        if (sk && typeof sk === "object" && sk.skill_id !== undefined) {
          skillSet.add(Number(sk.skill_id));
        } else {
          skillSet.add(Number(sk));
        }
      });
    }
    student.skill_ids = Array.from(skillSet).sort((a, b) => a - b);
    return { student, skillSet, wardInfo };
  }

  function runPipelineLocal(snapshot, payload, returnAllRanked = false) {
    const criteriaRows = snapshot.criteria;
    const criteriaCodes = criteriaRows.map((c) => c.code);
    const criteriaTypes = criteriaRows.map((c) => c.type);

    const { student, skillSet, wardInfo } = resolveStudentLocal(snapshot, payload);

    const presetKey =
      payload.ahp_preset || student.persona_preset || "default_40_30_20_10";
    const ahpMatrix =
      payload.ahp_matrix ||
      (snapshot.ahp_presets[presetKey] || snapshot.ahp_presets.default_40_30_20_10).matrix;
    const ahpResult = calculateAHP(ahpMatrix, criteriaCodes);

    let activeWeights = ahpResult.weights;
    if (payload.direct_weights && payload.direct_weights.length === criteriaCodes.length) {
      const s = payload.direct_weights.reduce((a, b) => a + Number(b), 0);
      if (s > 0) activeWeights = payload.direct_weights.map((x) => Number(x) / s);
    }

    const constraints = payload.constraints || {};
    const rawRadius =
      constraints.max_radius_km !== undefined
        ? constraints.max_radius_km
        : student.max_radius_km !== undefined
        ? student.max_radius_km
        : 25.0;
    const maxRadiusKm = Math.min(50.0, Math.max(0.5, Number(rawRadius)));
    const minSalary = Number(
      constraints.min_expected_salary !== undefined
        ? constraints.min_expected_salary
        : student.min_expected_salary || 0.0
    );
    const prefMode =
      constraints.preferred_work_mode !== undefined
        ? constraints.preferred_work_mode
        : student.preferred_work_mode || "Any";

    let levelsRaw = constraints.levels;
    if (!levelsRaw) {
      if (Array.isArray(student.preferred_levels)) {
        levelsRaw = student.preferred_levels;
      } else if (typeof student.preferred_levels_json === "string") {
        try {
          levelsRaw = JSON.parse(student.preferred_levels_json);
        } catch (e) {
          levelsRaw = ["Intern", "Fresher", "Junior", "Management Trainee"];
        }
      } else {
        levelsRaw = ["Intern", "Fresher", "Junior", "Management Trainee"];
      }
    }
    const allowedLevels = new Set(
      levelsRaw && levelsRaw.length > 0
        ? levelsRaw
        : ["Intern", "Fresher", "Junior", "Management Trainee"]
    );
    const allowSoftMismatch = Boolean(constraints.allow_soft_mismatch);

    const eligibleJobs = [];
    const rejectedJobsLog = [];
    const reasonCounts = {};
    Object.keys(REJECTION_REASON_LABELS).forEach((k) => {
      reasonCounts[k] = 0;
    });

    const stuGpa = Number(student.gpa !== undefined ? student.gpa : 3.0);
    const stuEng = Number(student.english_tier !== undefined ? student.english_tier : 3);
    const stuExp = Number(student.internship_months !== undefined ? student.internship_months : 0);
    const wardDistances =
      (snapshot.distances && snapshot.distances[student.ward_code]) || {};

    for (const job of snapshot.jobs) {
      const dKm =
        wardDistances[job.office_code] !== undefined
          ? Number(wardDistances[job.office_code])
          : haversineRoadKm(
              wardInfo.rep_lat,
              wardInfo.rep_lng,
              job.office_lat,
              job.office_lng
            );

      const evalRes = evaluateJobForStudent(student, skillSet, job, dKm);
      const reasons = [];
      const softWarnings = [];

      const wMode = job.work_mode;
      if (dKm > 50.0) {
        if (wMode !== "Remote") reasons.push("over_50km_not_remote");
      } else {
        if ((wMode === "Onsite" || wMode === "Hybrid") && dKm > maxRadiusKm) {
          reasons.push("exceeds_user_radius");
        }
      }

      if (prefMode && prefMode !== "Any" && wMode !== prefMode) {
        reasons.push("work_mode_mismatch");
      }
      if (allowedLevels.size > 0 && !allowedLevels.has(job.level)) {
        reasons.push("level_mismatch");
      }
      if (Number(job.salary_max) < minSalary) {
        reasons.push("below_min_salary");
      }

      const missingMand = evalRes.skill_analysis.mandatory_missing_count > 0;
      const gpaLow = stuGpa < Number(job.min_gpa);
      const engLow = stuEng < Number(job.min_english_tier);
      const expLow = stuExp < Number(job.min_exp_months);

      if (allowSoftMismatch) {
        if (missingMand) softWarnings.push(REJECTION_REASON_LABELS.missing_mandatory_skills);
        if (gpaLow) softWarnings.push(REJECTION_REASON_LABELS.below_min_gpa);
        if (engLow) softWarnings.push(REJECTION_REASON_LABELS.below_min_english);
        if (expLow) softWarnings.push(REJECTION_REASON_LABELS.below_min_experience);
      } else {
        if (missingMand) reasons.push("missing_mandatory_skills");
        if (gpaLow) reasons.push("below_min_gpa");
        if (engLow) reasons.push("below_min_english");
        if (expLow) reasons.push("below_min_experience");
      }

      if (reasons.length > 0) {
        reasons.forEach((rc) => {
          reasonCounts[rc] = (reasonCounts[rc] || 0) + 1;
        });
        rejectedJobsLog.push({
          job_id: job.id,
          job_code: job.job_code,
          title: job.title,
          company_short: job.company_short,
          office_name: job.office_name,
          work_mode: wMode,
          distance_km: round(dKm, 2),
          reason_codes: reasons,
          reasons_text: reasons.map((rc) => REJECTION_REASON_LABELS[rc]),
        });
      } else {
        eligibleJobs.push(
          Object.assign({}, job, {
            evaluation: evalRes,
            soft_warnings: softWarnings,
          })
        );
      }
    }

    const topsisRes = runTOPSISAndSAW(
      eligibleJobs,
      activeWeights,
      criteriaTypes,
      criteriaCodes
    );
    const rankedAll = topsisRes.ranked_jobs;

    // Aggregate Skill Gap Roadmap
    const skillStats = {};
    for (const job of snapshot.jobs) {
      const dKm =
        wardDistances[job.office_code] !== undefined
          ? Number(wardDistances[job.office_code])
          : 999.0;
      const geoOk = job.work_mode === "Remote" || dKm <= Math.min(50.0, maxRadiusKm);
      if (!geoOk) continue;

      for (const js of job.required_skills || []) {
        const sid = Number(js.skill_id);
        if (skillSet.has(sid)) continue;
        if (!skillStats[sid]) {
          skillStats[sid] = {
            skill_id: sid,
            skill_name: js.skill_name,
            category: js.skill_category,
            unlocks_mandatory_jobs: 0,
            boosts_optional_jobs: 0,
            total_weight_impact: 0.0,
            sample_jobs: [],
          };
        }
        const entry = skillStats[sid];
        if (Number(js.is_mandatory) === 1) entry.unlocks_mandatory_jobs += 1;
        else entry.boosts_optional_jobs += 1;
        entry.total_weight_impact = round(entry.total_weight_impact + Number(js.weight), 2);
        if (entry.sample_jobs.length < 3) {
          entry.sample_jobs.push(`${job.title} (${job.company_short})`);
        }
      }
    }

    const roadmap = Object.values(skillStats)
      .sort((a, b) => {
        if (b.unlocks_mandatory_jobs !== a.unlocks_mandatory_jobs)
          return b.unlocks_mandatory_jobs - a.unlocks_mandatory_jobs;
        if (b.total_weight_impact !== a.total_weight_impact)
          return b.total_weight_impact - a.total_weight_impact;
        return b.boosts_optional_jobs - a.boosts_optional_jobs;
      })
      .slice(0, 12);

    return {
      model_version: "v2_4criteria",
      student,
      criteria: criteriaRows,
      ahp: ahpResult,
      filter_report: {
        total_jobs: snapshot.jobs.length,
        eligible_count: eligibleJobs.length,
        rejected_count: rejectedJobsLog.length,
        max_radius_km: maxRadiusKm,
        min_expected_salary: minSalary,
        preferred_work_mode: prefMode,
        allow_soft_mismatch: allowSoftMismatch,
        reason_counts: reasonCounts,
        reason_labels: REJECTION_REASON_LABELS,
        rejected_jobs_sample: rejectedJobsLog.slice(0, 50),
      },
      topsis_matrices: topsisRes.matrices,
      ranked_jobs: returnAllRanked ? rankedAll : rankedAll.slice(0, 50),
      total_ranked: rankedAll.length,
      skill_gap_roadmap: roadmap,
    };
  }

  function runWhatIfLocal(snapshot, payload) {
    const baselineRes = runPipelineLocal(snapshot, payload, true);
    const simStudent = JSON.parse(JSON.stringify(baselineRes.student));
    const simSet = new Set((simStudent.skill_ids || []).map((x) => Number(x)));

    (payload.added_skill_ids || []).forEach((sid) => simSet.add(Number(sid)));
    (payload.added_skills || []).forEach((item) => {
      if (item && typeof item === "object" && item.skill_id !== undefined) {
        simSet.add(Number(item.skill_id));
      } else {
        simSet.add(Number(item));
      }
    });

    simStudent.skill_ids = Array.from(simSet).sort((a, b) => a - b);
    if (payload.simulated_english_tier !== undefined && payload.simulated_english_tier !== null) {
      simStudent.english_tier = Number(payload.simulated_english_tier);
    }
    if (
      payload.simulated_internship_months !== undefined &&
      payload.simulated_internship_months !== null
    ) {
      simStudent.internship_months = Number(payload.simulated_internship_months);
    }
    if (payload.simulated_gpa !== undefined && payload.simulated_gpa !== null) {
      simStudent.gpa = Number(payload.simulated_gpa);
    }

    const simPayload = Object.assign({}, payload, {
      student: simStudent,
      direct_weights: payload.simulated_weights || payload.direct_weights,
      ahp_matrix: payload.simulated_ahp_matrix || payload.ahp_matrix,
    });
    const simulatedRes = runPipelineLocal(snapshot, simPayload, true);

    const baseMap = {};
    baselineRes.ranked_jobs.forEach((j) => {
      baseMap[j.id] = {
        rank: j.topsis.rank,
        c_star: j.topsis.c_star,
        c1_skill: j.evaluation.criteria_values.C1,
        c2_salary: j.evaluation.criteria_values.C2,
        c4_profile: j.evaluation.criteria_values.C4,
      };
    });

    let newlyEligibleCount = 0;
    simulatedRes.ranked_jobs.forEach((j) => {
      if (!baseMap[j.id]) newlyEligibleCount += 1;
    });

    const comparison = simulatedRes.ranked_jobs.slice(0, 30).map((simJob) => {
      const b = baseMap[simJob.id];
      const isNewlyEligible = !b;
      const oldRank = b ? b.rank : null;
      const newRank = simJob.topsis.rank;
      const oldCStar = b ? b.c_star : null;
      const newCStar = simJob.topsis.c_star;

      return {
        job_id: simJob.id,
        job_code: simJob.job_code,
        title: simJob.title,
        company_short: simJob.company_short,
        office_name: simJob.office_name,
        work_mode: simJob.work_mode,
        level: simJob.level,
        newly_eligible: isNewlyEligible,
        old_rank: oldRank,
        new_rank: newRank,
        rank_delta: oldRank !== null ? oldRank - newRank : null,
        old_c_star: oldCStar !== null ? round(oldCStar, 4) : null,
        new_c_star: round(newCStar, 4),
        c_star_delta: oldCStar !== null ? round(newCStar - oldCStar, 4) : null,
        old_skill_score: b ? b.c1_skill : null,
        new_skill_score: simJob.evaluation.criteria_values.C1,
        salary_avg: simJob.evaluation.criteria_values.C2,
        distance_km: simJob.evaluation.distance_info.office_distance_km_display,
        new_profile_score: simJob.evaluation.criteria_values.C4,
      };
    });

    return {
      baseline_eligible_count: baselineRes.total_ranked,
      simulated_eligible_count: simulatedRes.total_ranked,
      newly_eligible_count: newlyEligibleCount,
      baseline_top5: baselineRes.ranked_jobs.slice(0, 5),
      simulated_top5: simulatedRes.ranked_jobs.slice(0, 5),
      comparison,
      simulated_weights: simulatedRes.topsis_matrices.weights,
    };
  }

  return {
    haversineRoadKm,
    calculateAHP,
    computeMajorScore,
    evaluateJobForStudent,
    runTOPSISAndSAW,
    runPipelineLocal,
    runWhatIfLocal,
    REJECTION_REASON_LABELS,
  };
});
