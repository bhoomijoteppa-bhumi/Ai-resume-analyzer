/* ==========================================================================
   AI Resume Analyzer — Frontend Controller & Dashboard Renderer
   ========================================================================== */

(function () {
  "use strict";

  const rolesData = window.APP_ROLES || {};
  let currentMode = "preset";
  let selectedFile = null;
  let lastAnalysis = window.INITIAL_ANALYSIS || null;

  // DOM References
  const form = document.getElementById("resumeForm");
  const fileInput = document.getElementById("resumeInput");
  const dropzone = document.getElementById("dropzone");
  const fileChip = document.getElementById("fileChip");
  const fileChipName = document.getElementById("fileChipName");
  const fileChipSize = document.getElementById("fileChipSize");
  const removeFileBtn = document.getElementById("removeFileBtn");

  const modeButtons = document.querySelectorAll(".mode-btn");
  const presetGroup = document.getElementById("presetRoleGroup");
  const customJdGroup = document.getElementById("customJdGroup");
  const roleSelect = document.getElementById("roleSelect");
  const customJdInput = document.getElementById("customJdInput");
  const rolePreview = document.getElementById("rolePreview");
  const rolePreviewTitle = document.getElementById("rolePreviewTitle");
  const rolePreviewPills = document.getElementById("rolePreviewPills");

  const formAlert = document.getElementById("formAlert");
  const formAlertText = document.getElementById("formAlertText");
  const submitBtn = document.getElementById("submitBtn");
  const submitBtnText = document.getElementById("submitBtnText");
  const submitSpinner = document.getElementById("submitSpinner");

  const dashboardSection = document.getElementById("dashboard-section");
  const toastEl = document.getElementById("toast");

  function showToast(message) {
    if (!toastEl) return;
    toastEl.textContent = message;
    toastEl.classList.add("show");
    setTimeout(() => toastEl.classList.remove("show"), 2600);
  }

  function showError(message) {
    if (!formAlert || !formAlertText) return;
    formAlertText.textContent = message;
    formAlert.classList.remove("hidden");
  }

  function clearError() {
    if (!formAlert) return;
    formAlert.classList.add("hidden");
  }

  function formatBytes(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function setLoading(isLoading, label = "Analyzing Resume...") {
    if (!submitBtn) return;
    submitBtn.disabled = isLoading;
    if (submitSpinner) submitSpinner.classList.toggle("hidden", !isLoading);
    if (submitBtnText) {
      submitBtnText.textContent = isLoading ? label : "Analyze Resume";
    }
  }

  function updateRolePreview() {
    if (!roleSelect || !rolePreview || !rolePreviewPills || !rolePreviewTitle) return;
    const roleName = roleSelect.value;
    const info = rolesData[roleName];
    if (!info || currentMode !== "preset") {
      rolePreview.classList.add("hidden");
      return;
    }
    rolePreviewTitle.textContent = `${info.title} — Key Required Skills`;
    rolePreviewPills.innerHTML = "";
    (info.required_skills || []).forEach((skill) => {
      const span = document.createElement("span");
      span.className = "mini-pill";
      span.textContent = skill;
      rolePreviewPills.appendChild(span);
    });
    rolePreview.classList.remove("hidden");
  }

  function setMode(mode) {
    currentMode = mode;
    clearError();
    modeButtons.forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.mode === mode);
    });
    if (presetGroup) presetGroup.classList.toggle("hidden", mode !== "preset");
    if (customJdGroup) customJdGroup.classList.toggle("hidden", mode !== "custom");
    if (roleSelect) roleSelect.required = mode === "preset";
    if (customJdInput) customJdInput.required = mode === "custom";
    updateRolePreview();
  }

  function handleSelectedFile(file) {
    clearError();
    if (!file) {
      selectedFile = null;
      if (fileChip) fileChip.classList.add("hidden");
      return;
    }
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      showError("Only PDF (.pdf) resume files are supported.");
      if (fileInput) fileInput.value = "";
      selectedFile = null;
      if (fileChip) fileChip.classList.add("hidden");
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      showError("File exceeds the 5 MB limit. Please upload a smaller PDF.");
      if (fileInput) fileInput.value = "";
      selectedFile = null;
      if (fileChip) fileChip.classList.add("hidden");
      return;
    }
    selectedFile = file;
    if (fileChipName) fileChipName.textContent = file.name;
    if (fileChipSize) fileChipSize.textContent = formatBytes(file.size);
    if (fileChip) fileChip.classList.remove("hidden");
  }

  // Event Listeners: Mode Switch
  modeButtons.forEach((btn) => {
    btn.addEventListener("click", () => setMode(btn.dataset.mode || "preset"));
  });

  if (roleSelect) {
    roleSelect.addEventListener("change", updateRolePreview);
  }

  // Event Listeners: File Input & Dropzone
  if (fileInput) {
    fileInput.addEventListener("change", (e) => {
      const file = e.target.files && e.target.files[0];
      handleSelectedFile(file || null);
    });
  }

  if (removeFileBtn) {
    removeFileBtn.addEventListener("click", () => {
      if (fileInput) fileInput.value = "";
      handleSelectedFile(null);
    });
  }

  if (dropzone) {
    ["dragenter", "dragover"].forEach((evtName) => {
      dropzone.addEventListener(evtName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.add("dragover");
      });
    });

    ["dragleave", "drop"].forEach((evtName) => {
      dropzone.addEventListener(evtName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.remove("dragover");
      });
    });

    dropzone.addEventListener("drop", (e) => {
      const files = e.dataTransfer && e.dataTransfer.files;
      if (files && files.length > 0) {
        if (fileInput) {
          const dt = new DataTransfer();
          dt.items.add(files[0]);
          fileInput.files = dt.files;
        }
        handleSelectedFile(files[0]);
      }
    });
  }

  // Submit PDF Analysis via AJAX
  if (form) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearError();

      const fileToSend = selectedFile || (fileInput && fileInput.files[0]);
      if (!fileToSend) {
        showError("Please upload a PDF resume first, or try a Sample Demo below.");
        return;
      }

      if (currentMode === "preset" && (!roleSelect || !roleSelect.value)) {
        showError("Please select a target job role.");
        return;
      }

      if (currentMode === "custom" && (!customJdInput || !customJdInput.value.trim())) {
        showError("Please paste a custom Job Description to match against.");
        return;
      }

      const formData = new FormData();
      formData.append("resume", fileToSend);
      formData.append("mode", currentMode);
      formData.append("role", roleSelect ? roleSelect.value : "");
      formData.append("custom_jd", customJdInput ? customJdInput.value.trim() : "");

      setLoading(true, "Extracting PDF & Analyzing...");
      try {
        const res = await fetch("/api/analyze", {
          method: "POST",
          body: formData,
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || "Failed to analyze resume.");
        }
        renderDashboard(data.analysis);
        showToast("Resume analysis completed!");
      } catch (err) {
        showError(err.message || "Network error while analyzing resume.");
      } finally {
        setLoading(false);
      }
    });
  }

  // Sample Demo Buttons
  async function runDemo(demoId) {
    clearError();
    setLoading(true, "Running Sample Demo...");
    try {
      const res = await fetch(`/api/demo/${encodeURIComponent(demoId)}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || "Unable to run sample demo.");
      }
      renderDashboard(data.analysis);
      showToast("Sample demo analyzed!");
    } catch (err) {
      showError(err.message || "Error running sample demo.");
    } finally {
      setLoading(false);
    }
  }

  document.querySelectorAll("[data-demo-id]").forEach((btn) => {
    btn.addEventListener("click", () => {
      runDemo(btn.dataset.demoId);
    });
  });

  // Hero "Run Sample Demo" quick button
  const heroDemoBtn = document.getElementById("heroDemoBtn");
  if (heroDemoBtn) {
    heroDemoBtn.addEventListener("click", () => runDemo("web_dev"));
  }

  // Role Explorer quick-select buttons
  document.querySelectorAll("[data-select-role]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const chosenRole = btn.dataset.selectRole;
      setMode("preset");
      if (roleSelect) {
        roleSelect.value = chosenRole;
        updateRolePreview();
      }
      const analyzerEl = document.getElementById("analyzer");
      if (analyzerEl) {
        analyzerEl.scrollIntoView({ behavior: "smooth", block: "center" });
      }
      showToast(`Selected role: ${chosenRole}`);
    });
  });

  // Dashboard Rendering Helpers
  function renderPills(containerId, items, pillClass, emptyText) {
    const el = document.getElementById(containerId);
    if (!el) return;
    el.innerHTML = "";
    if (!items || items.length === 0) {
      const span = document.createElement("span");
      span.className = "meta-tag";
      span.textContent = emptyText;
      el.appendChild(span);
      return;
    }
    items.forEach((item) => {
      const span = document.createElement("span");
      span.className = `skill-pill ${pillClass}`;
      span.textContent = item;
      el.appendChild(span);
    });
  }

  function setBar(barId, labelId, value) {
    const bar = document.getElementById(barId);
    const label = document.getElementById(labelId);
    const pct = Math.max(0, Math.min(100, Number(value) || 0));
    if (label) label.textContent = `${pct}%`;
    if (bar) {
      bar.style.width = "0%";
      requestAnimationFrame(() => {
        bar.style.width = `${pct}%`;
      });
    }
  }

  function renderDashboard(analysis) {
    if (!analysis || !dashboardSection) return;
    lastAnalysis = analysis;

    dashboardSection.classList.remove("hidden");

    // Top Summary
    document.getElementById("dashRoleTitle").textContent = `${analysis.role} Analysis`;
    document.getElementById("dashRoleSummary").textContent = analysis.role_summary || "";
    document.getElementById("dashFileTag").textContent = `File: ${analysis.metrics.filename}`;
    document.getElementById("dashSourceTag").textContent = `Source: ${analysis.metrics.source_type}`;
    document.getElementById("dashCosineTag").textContent = `TF-IDF Cosine: ${analysis.score_breakdown.raw_cosine_similarity}`;

    // Score Ring Animation
    const score = analysis.overall_score || 0;
    const scoreRing = document.getElementById("scoreRingProgress");
    const scoreText = document.getElementById("dashScoreValue");
    const verdictEl = document.getElementById("dashVerdict");
    if (scoreText) scoreText.textContent = `${score}%`;
    if (verdictEl) verdictEl.textContent = analysis.verdict;
    if (scoreRing) {
      const radius = 64;
      const circumference = 2 * Math.PI * radius;
      scoreRing.style.strokeDasharray = `${circumference}`;
      scoreRing.style.strokeDashoffset = `${circumference}`;
      requestAnimationFrame(() => {
        const offset = circumference - (score / 100) * circumference;
        scoreRing.style.strokeDashoffset = `${offset}`;
      });
    }

    // KPIs
    const reqTotal =
      analysis.skills.matched_required.length + analysis.skills.missing_required.length;
    document.getElementById("kpiReqMatch").textContent = reqTotal
      ? `${analysis.skills.matched_required.length} / ${reqTotal}`
      : `${analysis.skills.total_detected} found`;
    document.getElementById("kpiTotalSkills").textContent = `${analysis.skills.total_detected}`;
    document.getElementById("kpiExpLevel").textContent = analysis.experience.level;
    document.getElementById("kpiWordCount").textContent = `${analysis.metrics.word_count} words (${analysis.metrics.page_count}p)`;

    // Breakdown Bars
    setBar("barReqSkills", "valReqSkills", analysis.score_breakdown.required_skills_score);
    setBar("barSemantic", "valSemantic", analysis.score_breakdown.semantic_similarity_score);
    setBar("barPrefSkills", "valPrefSkills", analysis.score_breakdown.preferred_skills_score);
    setBar("barCompleteness", "valCompleteness", analysis.score_breakdown.completeness_score);

    // Skills Pills
    renderPills(
      "matchedRequiredPills",
      analysis.skills.matched_required,
      "pill-matched",
      "No core role skills matched yet"
    );
    renderPills(
      "missingRequiredPills",
      analysis.skills.missing_required,
      "pill-missing",
      "All core skills matched!"
    );
    renderPills(
      "matchedPreferredPills",
      analysis.skills.matched_preferred,
      "pill-bonus",
      "None detected"
    );
    renderPills(
      "missingPreferredPills",
      analysis.skills.missing_preferred,
      "pill-missing-soft",
      "All bonus skills matched!"
    );

    // Categorized Skills
    const catContainer = document.getElementById("skillsByCategory");
    if (catContainer) {
      catContainer.innerHTML = "";
      const byCat = analysis.skills.by_category || {};
      const entries = Object.entries(byCat);
      if (entries.length === 0) {
        catContainer.innerHTML = '<span class="meta-tag">No cataloged technical skills detected.</span>';
      } else {
        entries.forEach(([category, list]) => {
          const block = document.createElement("div");
          block.className = "category-block";
          const title = document.createElement("div");
          title.className = "category-name";
          title.textContent = category;
          const pills = document.createElement("div");
          pills.className = "pill-list";
          list.forEach((skill) => {
            const p = document.createElement("span");
            p.className = "skill-pill pill-bonus";
            p.textContent = skill;
            pills.appendChild(p);
          });
          block.appendChild(title);
          block.appendChild(pills);
          catContainer.appendChild(block);
        });
      }
    }

    // Education List
    const eduList = document.getElementById("educationList");
    if (eduList) {
      eduList.innerHTML = "";
      const entries = analysis.education.entries || [];
      if (entries.length === 0) {
        eduList.innerHTML = `<li class="info-item"><strong>Education Status</strong><span>${analysis.education.summary}</span></li>`;
      } else {
        entries.forEach((edu) => {
          const li = document.createElement("li");
          li.className = "info-item";
          const title = document.createElement("strong");
          title.textContent = edu.title;
          const meta = document.createElement("span");
          meta.textContent = `Period: ${edu.period} • Grade: ${edu.grade}`;
          li.appendChild(title);
          li.appendChild(meta);
          eduList.appendChild(li);
        });
      }
    }

    // Experience & Projects List
    const expList = document.getElementById("experienceList");
    if (expList) {
      expList.innerHTML = "";
      const expEntries = analysis.experience.entries || [];
      const projects = analysis.experience.projects || [];
      const certs = analysis.experience.certifications || [];

      if (expEntries.length === 0 && projects.length === 0) {
        expList.innerHTML =
          '<li class="info-item"><strong>No Work or Project Entries Detected</strong><span>Add internships, jobs, or academic projects with clear titles and dates.</span></li>';
      } else {
        expEntries.forEach((item) => {
          const li = document.createElement("li");
          li.className = "info-item";
          const strong = document.createElement("strong");
          strong.textContent = item;
          const span = document.createElement("span");
          span.textContent = "Work / Internship Experience";
          li.appendChild(strong);
          li.appendChild(span);
          expList.appendChild(li);
        });
        projects.forEach((proj) => {
          const li = document.createElement("li");
          li.className = "info-item";
          const strong = document.createElement("strong");
          strong.textContent = proj;
          const span = document.createElement("span");
          span.textContent = "Detected Project";
          li.appendChild(strong);
          li.appendChild(span);
          expList.appendChild(li);
        });
        certs.forEach((cert) => {
          const li = document.createElement("li");
          li.className = "info-item";
          const strong = document.createElement("strong");
          strong.textContent = cert;
          const span = document.createElement("span");
          span.textContent = "Certification";
          li.appendChild(strong);
          li.appendChild(span);
          expList.appendChild(li);
        });
      }
    }

    // Contact & Profile Signals
    const contactGrid = document.getElementById("contactSignals");
    if (contactGrid) {
      contactGrid.innerHTML = "";
      const checks = [
        { label: "Email Address", ok: analysis.contact.has_email },
        { label: "Phone Number", ok: analysis.contact.has_phone },
        { label: "GitHub Profile", ok: analysis.contact.has_github },
        { label: "LinkedIn Profile", ok: analysis.contact.has_linkedin },
        {
          label: `Action Verbs (${analysis.metrics.action_verbs_count})`,
          ok: analysis.metrics.action_verbs_count >= 3,
        },
        {
          label: `Quantified Metrics (${analysis.metrics.quantified_metrics_count})`,
          ok: analysis.metrics.quantified_metrics_count >= 2,
        },
      ];
      checks.forEach((c) => {
        const div = document.createElement("div");
        div.className = `contact-badge ${c.ok ? "ok" : "miss"}`;
        div.innerHTML = `<span>${c.label}</span><span>${c.ok ? "Found" : "Missing"}</span>`;
        contactGrid.appendChild(div);
      });
    }

    // Improvement Suggestions
    const sugContainer = document.getElementById("suggestionsList");
    if (sugContainer) {
      sugContainer.innerHTML = "";
      (analysis.suggestions || []).forEach((s) => {
        const card = document.createElement("div");
        card.className = `suggestion-card ${s.priority}`;
        const head = document.createElement("div");
        head.className = "suggestion-head";
        const strong = document.createElement("strong");
        strong.textContent = s.title;
        const badge = document.createElement("span");
        badge.className = `priority-tag ${s.priority}`;
        badge.textContent = s.priority;
        head.appendChild(strong);
        head.appendChild(badge);
        const p = document.createElement("p");
        p.textContent = s.detail;
        card.appendChild(head);
        card.appendChild(p);
        sugContainer.appendChild(card);
      });
    }

    // Extracted Text Preview
    const previewEl = document.getElementById("extractedPreviewBox");
    if (previewEl) {
      previewEl.textContent = analysis.extracted_preview || "No text preview available.";
    }

    // Reset to Overview tab & scroll smoothly
    activateDashTab("overview");
    dashboardSection.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  // Dashboard Tabs
  const dashTabs = document.querySelectorAll(".dash-tab");
  function activateDashTab(tabName) {
    dashTabs.forEach((t) => t.classList.toggle("active", t.dataset.tab === tabName));
    document.querySelectorAll(".dash-tab-panel").forEach((panel) => {
      panel.classList.toggle("hidden", panel.dataset.panel !== tabName);
    });
  }

  dashTabs.forEach((tab) => {
    tab.addEventListener("click", () => activateDashTab(tab.dataset.tab));
  });

  // Dashboard Action Buttons
  const printBtn = document.getElementById("printReportBtn");
  if (printBtn) {
    printBtn.addEventListener("click", () => window.print());
  }

  const downloadJsonBtn = document.getElementById("downloadJsonBtn");
  if (downloadJsonBtn) {
    downloadJsonBtn.addEventListener("click", () => {
      if (!lastAnalysis) return;
      const blob = new Blob([JSON.stringify(lastAnalysis, null, 2)], {
        type: "application/json",
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `resume_analysis_${(lastAnalysis.role || "report").toLowerCase().replace(/\s+/g, "_")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      showToast("JSON analysis report downloaded!");
    });
  }

  const copySuggestionsBtn = document.getElementById("copySuggestionsBtn");
  if (copySuggestionsBtn) {
    copySuggestionsBtn.addEventListener("click", async () => {
      if (!lastAnalysis || !lastAnalysis.suggestions) return;
      const lines = lastAnalysis.suggestions.map(
        (s, idx) => `${idx + 1}. [${s.priority}] ${s.title}\n   ${s.detail}`
      );
      const text = `AI Resume Analyzer Suggestions (${lastAnalysis.role} - ${lastAnalysis.overall_score}% Match)\n\n${lines.join("\n\n")}`;
      try {
        await navigator.clipboard.writeText(text);
        showToast("Suggestions copied to clipboard!");
      } catch (_err) {
        showToast("Unable to copy automatically — please select text manually.");
      }
    });
  }

  const analyzeAnotherBtn = document.getElementById("analyzeAnotherBtn");
  if (analyzeAnotherBtn) {
    analyzeAnotherBtn.addEventListener("click", () => {
      const analyzerEl = document.getElementById("analyzer");
      if (analyzerEl) {
        analyzerEl.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    });
  }

  // Initialize role preview and fallback result if present
  updateRolePreview();
  if (window.INITIAL_ANALYSIS) {
    renderDashboard(window.INITIAL_ANALYSIS);
  }
})();
