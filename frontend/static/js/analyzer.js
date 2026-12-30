/* ==========================================================================
   Resume Analyzer Page — Upload, Role Preview, API Integration,
   Animated Radial Progress Circle, Dashboard Rendering & SQLite History
   ========================================================================== */

(function () {
  const rolesDataEl = document.getElementById("rolesDataJson");
  if (!rolesDataEl) return;

  const ROLES_DATA = JSON.parse(rolesDataEl.textContent || "{}");
  const RING_RADIUS = 76;
  const RING_CIRCUMFERENCE = 2 * Math.PI * RING_RADIUS;

  // DOM References
  const form = document.getElementById("resumeForm");
  const modeInput = document.getElementById("modeInput");
  const modeButtons = document.querySelectorAll(".mode-btn");
  const presetRoleGroup = document.getElementById("presetRoleGroup");
  const customJdGroup = document.getElementById("customJdGroup");
  const roleSelect = document.getElementById("roleSelect");
  const customJdInput = document.getElementById("customJdInput");
  const rolePreview = document.getElementById("rolePreview");
  const rolePreviewTitle = document.getElementById("rolePreviewTitle");
  const rolePreviewSummary = document.getElementById("rolePreviewSummary");
  const rolePreviewPills = document.getElementById("rolePreviewPills");

  const dropzone = document.getElementById("dropzone");
  const resumeInput = document.getElementById("resumeInput");
  const fileChip = document.getElementById("fileChip");
  const fileChipName = document.getElementById("fileChipName");
  const fileChipSize = document.getElementById("fileChipSize");
  const removeFileBtn = document.getElementById("removeFileBtn");

  const formAlert = document.getElementById("formAlert");
  const formAlertText = document.getElementById("formAlertText");
  const submitBtn = document.getElementById("submitBtn");
  const submitSpinner = document.getElementById("submitSpinner");
  const submitBtnText = document.getElementById("submitBtnText");

  const dashboardSection = document.getElementById("dashboardSection");
  const historyTableBody = document.getElementById("historyTableBody");
  const refreshHistoryBtn = document.getElementById("refreshHistoryBtn");

  let selectedFile = null;
  let currentAnalysis = null;

  function showError(msg) {
    formAlertText.textContent = msg;
    formAlert.classList.remove("hidden");
    formAlert.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function clearError() {
    formAlert.classList.add("hidden");
    formAlertText.textContent = "";
  }

  function formatBytes(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function setLoading(isLoading, label = "Analyzing PDF...") {
    submitBtn.disabled = isLoading;
    submitSpinner.classList.toggle("hidden", !isLoading);
    submitBtnText.textContent = isLoading ? label : "Analyze Resume";
    document.querySelectorAll(".sample-analyze-btn").forEach((btn) => {
      btn.disabled = isLoading;
    });
  }

  function createChip(text, cls) {
    const span = document.createElement("span");
    span.className = `chip ${cls}`;
    span.textContent = text;
    return span;
  }

  function renderChipList(container, items, cls, emptyText) {
    container.innerHTML = "";
    if (!items || items.length === 0) {
      const note = document.createElement("span");
      note.className = "muted-note";
      note.textContent = emptyText;
      container.appendChild(note);
      return;
    }
    items.forEach((item) => container.appendChild(createChip(item, cls)));
  }

  function validatePdfFile(file) {
    if (!file) return "Please select a PDF resume file to upload.";
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      return "Invalid file format. Only PDF (.pdf) files are accepted.";
    }
    if (file.size === 0) {
      return "The selected PDF file is empty (0 bytes).";
    }
    if (file.size > 5 * 1024 * 1024) {
      return "File is too large. Maximum allowed PDF size is 5 MB.";
    }
    return null;
  }

  function setSelectedFile(file) {
    const err = validatePdfFile(file);
    if (err) {
      selectedFile = null;
      resumeInput.value = "";
      fileChip.classList.add("hidden");
      showError(err);
      return;
    }
    clearError();
    selectedFile = file;
    fileChipName.textContent = file.name;
    fileChipSize.textContent = formatBytes(file.size);
    fileChip.classList.remove("hidden");
  }

  function updateRolePreview() {
    const roleName = roleSelect.value;
    const info = ROLES_DATA[roleName];
    if (!info || modeInput.value === "custom") {
      rolePreview.classList.add("hidden");
      return;
    }
    rolePreviewTitle.textContent = `${info.title} — ${info.category}`;
    rolePreviewSummary.textContent = info.summary;
    rolePreviewPills.innerHTML = "";
    info.required_skills.forEach((skill) => {
      const pill = document.createElement("span");
      pill.className = "skill-chip";
      pill.textContent = skill;
      rolePreviewPills.appendChild(pill);
    });
    rolePreview.classList.remove("hidden");
  }

  // Mode Switch (Preset Role vs Custom JD)
  modeButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const mode = btn.dataset.mode;
      modeInput.value = mode;
      modeButtons.forEach((b) => {
        const active = b === btn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-selected", String(active));
      });
      presetRoleGroup.classList.toggle("hidden", mode === "custom");
      customJdGroup.classList.toggle("hidden", mode !== "custom");
      updateRolePreview();
      clearError();
    });
  });

  roleSelect.addEventListener("change", () => {
    updateRolePreview();
    clearError();
  });

  // File Input & Drag-and-Drop
  resumeInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  });

  removeFileBtn.addEventListener("click", () => {
    selectedFile = null;
    resumeInput.value = "";
    fileChip.classList.add("hidden");
  });

  ["dragenter", "dragover"].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropzone.classList.add("dragover");
    });
  });

  ["dragleave", "drop"].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropzone.classList.remove("dragover");
    });
  });

  dropzone.addEventListener("drop", (e) => {
    const files = e.dataTransfer?.files;
    if (files && files[0]) {
      setSelectedFile(files[0]);
    }
  });

  // Animate circular progress gauge
  function animateScoreCircle(score) {
    const progressEl = document.getElementById("scoreRingProgress");
    const valueEl = document.getElementById("dashScoreValue");
    const clamped = Math.max(0, Math.min(100, Number(score) || 0));
    const offset = RING_CIRCUMFERENCE - (clamped / 100) * RING_CIRCUMFERENCE;

    progressEl.style.strokeDasharray = `${RING_CIRCUMFERENCE}`;
    progressEl.style.strokeDashoffset = `${RING_CIRCUMFERENCE}`;
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        progressEl.style.strokeDashoffset = `${offset}`;
      });
    });

    const duration = 700;
    const start = performance.now();
    function tick(now) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      valueEl.textContent = `${(clamped * eased).toFixed(progress < 1 ? 0 : 1).replace(/\.0$/, "")}%`;
      if (progress < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  function animateBar(barId, valId, pct) {
    const clamped = Math.max(0, Math.min(100, Number(pct) || 0));
    const bar = document.getElementById(barId);
    const val = document.getElementById(valId);
    val.textContent = `${clamped.toFixed(1).replace(/\.0$/, "")}%`;
    bar.style.width = "0%";
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        bar.style.width = `${clamped}%`;
      });
    });
  }

  function renderAnalysisDashboard(analysis, scrollToDash = true) {
    currentAnalysis = analysis;
    dashboardSection.classList.remove("hidden");

    const meta = analysis.meta || {};
    const breakdown = analysis.breakdown || {};
    const engines = analysis.engines || {};

    document.getElementById("dashRoleTitle").textContent = analysis.target_role;
    document.getElementById("dashRoleSummary").textContent = analysis.target_summary || "";
    document.getElementById("dashFileTag").textContent = meta.filename || "resume.pdf";
    document.getElementById("dashSourceTag").textContent = meta.source_type || "PDF Upload";
    document.getElementById("dashCosineTag").textContent = `Cosine: ${breakdown.raw_cosine_similarity ?? 0}`;
    document.getElementById("dashEngineTag").textContent = engines.similarity_engine || "TF-IDF";

    const scoreCard = document.getElementById("scoreCard");
    scoreCard.className = `score-card level-${analysis.verdict_level || "moderate"}`;

    const verdictEl = document.getElementById("dashVerdict");
    verdictEl.textContent = analysis.verdict || "Analyzed";
    verdictEl.className = `verdict-pill level-${analysis.verdict_level || "moderate"}`;

    animateScoreCircle(analysis.match_score);

    // KPIs
    document.getElementById("kpiReqMatch").textContent =
      `${(analysis.matched_required_skills || []).length} / ${(analysis.required_skills || []).length}`;
    document.getElementById("kpiReqMissing").textContent =
      `${(analysis.missing_required_skills || []).length}`;
    document.getElementById("kpiTotalSkills").textContent =
      `${(analysis.detected_skills || []).length}`;
    document.getElementById("kpiWordCount").textContent = `${analysis.word_count || 0}`;

    // Score Breakdown Bars
    animateBar("barReqSkills", "valReqSkills", breakdown.required_skills_score);
    animateBar("barSemantic", "valSemantic", breakdown.semantic_similarity_score);
    animateBar("barPrefSkills", "valPrefSkills", breakdown.preferred_skills_score);
    animateBar("barQuality", "valQuality", breakdown.quality_score);

    // Matched Skills
    document.getElementById("matchedBadgeCount").textContent =
      String((analysis.matched_required_skills || []).length);
    renderChipList(
      document.getElementById("matchedSkillsList"),
      analysis.matched_required_skills,
      "chip-emerald",
      "No required role skills matched yet."
    );
    renderChipList(
      document.getElementById("matchedPrefList"),
      analysis.matched_preferred_skills,
      "chip-sky",
      "No preferred bonus skills detected."
    );

    // Missing Skills
    document.getElementById("missingBadgeCount").textContent =
      String((analysis.missing_required_skills || []).length);
    renderChipList(
      document.getElementById("missingSkillsList"),
      analysis.missing_required_skills,
      "chip-red",
      "Excellent — all core required skills were found!"
    );
    renderChipList(
      document.getElementById("missingPrefList"),
      analysis.missing_preferred_skills,
      "chip-amber",
      "All preferred bonus skills are covered!"
    );

    // Suggestions
    const suggestions = analysis.suggestions || [];
    document.getElementById("suggestionsCount").textContent = String(suggestions.length);
    const sugContainer = document.getElementById("suggestionsList");
    sugContainer.innerHTML = "";
    suggestions.forEach((tip) => {
      const card = document.createElement("div");
      card.className = `suggestion-card priority-${tip.priority || "medium"}`;

      const tag = document.createElement("span");
      tag.className = "priority-tag";
      tag.textContent = `${(tip.priority || "medium").toUpperCase()} PRIORITY`;

      const title = document.createElement("h4");
      title.textContent = tip.title;

      const detail = document.createElement("p");
      detail.textContent = tip.detail;

      card.append(tag, title, detail);
      sugContainer.appendChild(card);
    });

    // All Detected Skills by Category
    const byCat = analysis.skills_by_category || {};
    document.getElementById("allSkillsCount").textContent =
      String((analysis.detected_skills || []).length);
    const catContainer = document.getElementById("skillsByCategory");
    catContainer.innerHTML = "";
    const catNames = Object.keys(byCat);
    if (catNames.length === 0) {
      const empty = document.createElement("span");
      empty.className = "muted-note";
      empty.textContent = "No recognized technical skills detected.";
      catContainer.appendChild(empty);
    } else {
      catNames.forEach((cat) => {
        const block = document.createElement("div");
        block.className = "cat-block";
        const heading = document.createElement("strong");
        heading.textContent = cat;
        const cloud = document.createElement("div");
        cloud.className = "badge-cloud";
        byCat[cat].forEach((skill) => cloud.appendChild(createChip(skill, "chip-blue")));
        block.append(heading, cloud);
        catContainer.appendChild(block);
      });
    }

    // Top Keywords
    renderChipList(
      document.getElementById("topKeywordsList"),
      analysis.top_keywords,
      "chip-slate",
      "No strong overlapping keywords found."
    );

    // Contact & Profile Snapshot
    const contact = analysis.contact || {};
    const contactGrid = document.getElementById("contactGrid");
    contactGrid.innerHTML = "";
    [
      { label: contact.has_email ? `Email: ${contact.email}` : "Email Missing", ok: contact.has_email },
      { label: contact.has_phone ? "Phone Found" : "Phone Missing", ok: contact.has_phone },
      { label: contact.has_github ? "GitHub Linked" : "No GitHub Link", ok: contact.has_github },
      { label: contact.has_linkedin ? "LinkedIn Linked" : "No LinkedIn Link", ok: contact.has_linkedin },
    ].forEach((item) => {
      contactGrid.appendChild(createChip(item.label, item.ok ? "chip-emerald" : "chip-amber"));
    });

    const exp = analysis.experience || {};
    const edu = analysis.education || {};
    document.getElementById("experienceMeta").textContent =
      `Experience Level: ${exp.level || "N/A"} • Education: ${edu.detected ? "Detected" : "Not clearly detected"}`;

    const eduListEl = document.getElementById("educationList");
    eduListEl.innerHTML = "";
    if (edu.entries && edu.entries.length > 0) {
      const lbl = document.createElement("strong");
      lbl.textContent = "Education";
      const ul = document.createElement("ul");
      edu.entries.forEach((entry) => {
        const li = document.createElement("li");
        li.textContent = `${entry.title} (${entry.period})`;
        ul.appendChild(li);
      });
      eduListEl.append(lbl, ul);
    }

    const projListEl = document.getElementById("projectsList");
    projListEl.innerHTML = "";
    if (exp.projects && exp.projects.length > 0) {
      const lbl = document.createElement("strong");
      lbl.textContent = "Detected Projects";
      const ul = document.createElement("ul");
      exp.projects.forEach((proj) => {
        const li = document.createElement("li");
        li.textContent = proj;
        ul.appendChild(li);
      });
      projListEl.append(lbl, ul);
    }

    document.getElementById("extractedTextPreview").textContent =
      analysis.text_preview || "Preview unavailable.";

    if (scrollToDash) {
      dashboardSection.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  // Refresh SQLite History Table
  async function loadHistory() {
    try {
      const res = await fetch("/api/history?limit=10");
      if (!res.ok) return;
      const data = await res.json();
      const rows = data.history || [];
      historyTableBody.innerHTML = "";
      if (rows.length === 0) {
        const tr = document.createElement("tr");
        tr.className = "empty-row";
        const td = document.createElement("td");
        td.colSpan = 7;
        td.textContent = "No analyses saved yet. Upload a PDF or test a sample resume above!";
        tr.appendChild(td);
        historyTableBody.appendChild(tr);
        return;
      }

      rows.forEach((row) => {
        const tr = document.createElement("tr");
        tr.dataset.historyId = String(row.id);

        const tdFile = document.createElement("td");
        const strong = document.createElement("strong");
        strong.textContent = row.filename;
        tdFile.appendChild(strong);

        const tdRole = document.createElement("td");
        tdRole.textContent = row.target_role;

        const tdScore = document.createElement("td");
        const scoreSpan = document.createElement("span");
        scoreSpan.className = "score-mini";
        scoreSpan.textContent = `${row.match_score}%`;
        tdScore.appendChild(scoreSpan);

        const tdCounts = document.createElement("td");
        tdCounts.textContent = `${row.matched_count} matched • ${row.missing_count} missing`;

        const tdVerdict = document.createElement("td");
        const vSpan = document.createElement("span");
        vSpan.className = "verdict-mini";
        vSpan.textContent = row.verdict;
        tdVerdict.appendChild(vSpan);

        const tdExt = document.createElement("td");
        const extSpan = document.createElement("span");
        extSpan.className = "extractor-tag";
        extSpan.textContent = row.extractor;
        tdExt.appendChild(extSpan);

        const tdActions = document.createElement("td");
        tdActions.className = "table-actions";
        const viewBtn = document.createElement("button");
        viewBtn.type = "button";
        viewBtn.className = "btn btn-soft btn-xs history-view-btn";
        viewBtn.dataset.id = String(row.id);
        viewBtn.textContent = "View";
        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "btn btn-danger-ghost btn-xs history-delete-btn";
        delBtn.dataset.id = String(row.id);
        delBtn.textContent = "Delete";
        tdActions.append(viewBtn, delBtn);

        tr.append(tdFile, tdRole, tdScore, tdCounts, tdVerdict, tdExt, tdActions);
        historyTableBody.appendChild(tr);
      });
    } catch (_err) {
      // Quietly ignore transient fetch errors
    }
  }

  // Form Submission
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearError();

    const mode = modeInput.value;
    const fileToSend = selectedFile || (resumeInput.files && resumeInput.files[0]);
    const fileErr = validatePdfFile(fileToSend);
    if (fileErr) {
      showError(fileErr);
      return;
    }

    if (mode === "preset" && !roleSelect.value) {
      showError("Please select a target job role from the dropdown.");
      return;
    }
    if (mode === "custom" && !customJdInput.value.trim()) {
      showError("Please paste a custom Job Description to analyze against.");
      return;
    }

    const formData = new FormData();
    formData.append("resume", fileToSend);
    formData.append("mode", mode);
    formData.append("role", roleSelect.value);
    formData.append("custom_jd", customJdInput.value.trim());

    setLoading(true, "Extracting PDF & Running NLP...");
    try {
      const response = await fetch("/api/analyze", { method: "POST", body: formData });
      const data = await response.json();
      if (!response.ok || data.error) {
        showError(data.error || "Unable to analyze the PDF resume.");
        return;
      }
      renderAnalysisDashboard(data.analysis, true);
      window.showToast("Analysis complete and saved to SQLite!");
      loadHistory();
    } catch (_err) {
      showError("Network error while connecting to the Flask server. Please verify it is running.");
    } finally {
      setLoading(false);
    }
  });

  // Sample PDF Analyze Buttons
  document.querySelectorAll(".sample-analyze-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      clearError();
      const sampleId = btn.dataset.sampleId;
      const defaultRole = btn.dataset.sampleRole;
      const targetRole =
        modeInput.value === "preset" && roleSelect.value ? roleSelect.value : defaultRole;
      const customJd = modeInput.value === "custom" ? customJdInput.value.trim() : "";

      setLoading(true, "Analyzing Sample PDF...");
      try {
        const response = await fetch(`/api/test-sample/${sampleId}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ role: targetRole, custom_jd: customJd }),
        });
        const data = await response.json();
        if (!response.ok || data.error) {
          showError(data.error || "Sample analysis failed.");
          return;
        }
        renderAnalysisDashboard(data.analysis, true);
        window.showToast(`Sample PDF analyzed against ${data.analysis.target_role}!`);
        loadHistory();
      } catch (_err) {
        showError("Unable to reach the Flask backend for sample PDF testing.");
      } finally {
        setLoading(false);
      }
    });
  });

  // History View / Delete Actions
  historyTableBody.addEventListener("click", async (e) => {
    const viewBtn = e.target.closest(".history-view-btn");
    if (viewBtn) {
      const id = viewBtn.dataset.id;
      try {
        const res = await fetch(`/api/history/${id}`);
        const data = await res.json();
        if (res.ok && data.analysis) {
          renderAnalysisDashboard(data.analysis, true);
          window.showToast("Loaded saved report from SQLite.");
        }
      } catch (_err) {
        window.showToast("Could not load saved report.");
      }
      return;
    }

    const delBtn = e.target.closest(".history-delete-btn");
    if (delBtn) {
      const id = delBtn.dataset.id;
      try {
        const res = await fetch(`/api/history/${id}`, { method: "DELETE" });
        if (res.ok) {
          window.showToast("Deleted record from SQLite history.");
          loadHistory();
        }
      } catch (_err) {
        window.showToast("Failed to delete record.");
      }
    }
  });

  if (refreshHistoryBtn) {
    refreshHistoryBtn.addEventListener("click", () => {
      loadHistory();
      window.showToast("History refreshed.");
    });
  }

  // Dashboard Action Buttons
  document.getElementById("copySuggestionsBtn").addEventListener("click", async () => {
    if (!currentAnalysis) return;
    const text = (currentAnalysis.suggestions || [])
      .map((s, i) => `${i + 1}. [${s.priority.toUpperCase()}] ${s.title}\n   ${s.detail}`)
      .join("\n\n");
    try {
      await navigator.clipboard.writeText(
        `AI Resume Analyzer Suggestions (${currentAnalysis.target_role} — ${currentAnalysis.match_score}%)\n\n${text}`
      );
      window.showToast("Improvement suggestions copied!");
    } catch (_err) {
      window.showToast("Copy blocked by browser permissions.");
    }
  });

  document.getElementById("downloadJsonBtn").addEventListener("click", () => {
    if (!currentAnalysis) return;
    const blob = new Blob([JSON.stringify(currentAnalysis, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `resume-analysis-${(currentAnalysis.target_role || "report")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")}.json`;
    a.click();
    URL.revokeObjectURL(url);
    window.showToast("JSON report exported.");
  });

  document.getElementById("printReportBtn").addEventListener("click", () => {
    window.print();
  });

  document.getElementById("analyzeAnotherBtn").addEventListener("click", () => {
    selectedFile = null;
    resumeInput.value = "";
    fileChip.classList.add("hidden");
    clearError();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  // Initialize role preview if preselected via query string
  updateRolePreview();
})();
