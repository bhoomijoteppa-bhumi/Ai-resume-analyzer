/* ==========================================================================
   AI Resume Analyzer Using AI — Frontend Controller & Dashboard Renderer
   ========================================================================== */

(function () {
  "use strict";

  const rolesData = window.APP_ROLES || {};
  let currentMode = "preset";
  let selectedFile = null;
  let lastAnalysis = null;

  // DOM References
  const form = document.getElementById("resumeForm");
  const modeInput = document.getElementById("modeInput");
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

  const dashboardSection = document.getElementById("dashboardSection");
  const scoreCard = document.getElementById("scoreCard");
  const toastEl = document.getElementById("toast");

  const mobileMenuBtn = document.getElementById("mobileMenuBtn");
  const navLinks = document.getElementById("navLinks");

  // Mobile Menu Toggle
  if (mobileMenuBtn && navLinks) {
    mobileMenuBtn.addEventListener("click", () => {
      const isOpen = navLinks.classList.toggle("open");
      mobileMenuBtn.setAttribute("aria-expanded", String(isOpen));
    });
    navLinks.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        navLinks.classList.remove("open");
        mobileMenuBtn.setAttribute("aria-expanded", "false");
      });
    });
  }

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
    if (formAlert) formAlert.classList.add("hidden");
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
    if (!roleSelect || !rolePreview || !rolePreviewTitle || !rolePreviewPills) return;
    const roleName = roleSelect.value;
    const info = rolesData[roleName];
    if (!info || currentMode !== "preset") {
      rolePreview.classList.add("hidden");
      return;
    }
    rolePreviewTitle.textContent = `${info.title} — Required Skills`;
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
    if (modeInput) modeInput.value = mode;
    clearError();
    modeButtons.forEach((btn) => {
      const active = btn.dataset.mode === mode;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", String(active));
    });
    if (presetGroup) presetGroup.classList.toggle("hidden", mode !== "preset");
    if (customJdGroup) customJdGroup.classList.toggle("hidden", mode !== "custom");
    if (roleSelect) roleSelect.required = mode === "preset";
    if (customJdInput) customJdInput.required = mode === "custom";
    updateRolePreview();
  }

  function validateAndSetFile(file) {
    clearError();
    if (!file) {
      selectedFile = null;
      if (fileChip) fileChip.classList.add("hidden");
      return;
    }
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      showError("Invalid file type. Only PDF (.pdf) resume files are allowed.");
      if (fileInput) fileInput.value = "";
      selectedFile = null;
      if (fileChip) fileChip.classList.add("hidden");
      return;
    }
    if (file.size === 0) {
      showError("The selected PDF file is empty (0 bytes).");
      if (fileInput) fileInput.value = "";
      selectedFile = null;
      if (fileChip) fileChip.classList.add("hidden");
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      showError("File size exceeds 5 MB. Please upload a smaller PDF resume.");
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

  // Mode toggle & role dropdown
  modeButtons.forEach((btn) => {
    btn.addEventListener("click", () => setMode(btn.dataset.mode || "preset"));
  });

  if (roleSelect) {
    roleSelect.addEventListener("change", updateRolePreview);
  }

  // File input & drag-and-drop
  if (fileInput) {
    fileInput.addEventListener("change", (e) => {
      const file = e.target.files && e.target.files[0];
      validateAndSetFile(file || null);
    });
  }

  if (removeFileBtn) {
    removeFileBtn.addEventListener("click", () => {
      if (fileInput) fileInput.value = "";
      validateAndSetFile(null);
    });
  }

  if (dropzone) {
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
      const files = e.dataTransfer && e.dataTransfer.files;
      if (files && files.length > 0) {
        if (fileInput) {
          try {
            const dt = new DataTransfer();
            dt.items.add(files[0]);
            fileInput.files = dt.files;
          } catch (_err) {
            // Fallback uses selectedFile directly
          }
        }
        validateAndSetFile(files[0]);
      }
    });
  }

  // Form Submission -> Flask /api/analyze
  if (form) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearError();

      const fileToSend = selectedFile || (fileInput && fileInput.files && fileInput.files[0]);
      if (!fileToSend) {
        showError("Please upload a PDF resume first.");
        return;
      }

      if (currentMode === "preset" && (!roleSelect || !roleSelect.value)) {
        showError("Please select a target job role from the dropdown.");
        return;
      }

      if (currentMode === "custom" && (!customJdInput || !customJdInput.value.trim())) {
        showError("Please paste a custom Job Description.");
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
          throw new Error(data.error || "Unable to analyze the uploaded PDF.");
        }
        renderDashboard(data.analysis);
        showToast("Analysis completed successfully!");
      } catch (err) {
        showError(err.message || "Network error. Please verify Flask is running.");
      } finally {
        setLoading(false);
      }
    });
  }

  // Sample PDF test buttons (reads real generated PDF via PyPDF2 + Scikit-learn)
  async function analyzeSamplePdf(sampleId) {
    clearError();
    setLoading(true, "Reading Sample PDF...");
    try {
      const res = await fetch(`/api/test-sample/${encodeURIComponent(sampleId)}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || "Unable to analyze sample PDF.");
      }
      renderDashboard(data.analysis);
      showToast("Sample PDF analyzed with PyPDF2 & Scikit-learn!");
    } catch (err) {
      showError(err.message || "Error communicating with backend.");
    } finally {
      setLoading(false);
    }
  }

  document.querySelectorAll("[data-sample-id]").forEach((btn) => {
    btn.addEventListener("click", () => analyzeSamplePdf(btn.dataset.sampleId));
  });

  // Quick role selection buttons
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

  // Safe Rendering Helpers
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

    // Header Metadata
    document.getElementById("dashRoleTitle").textContent = `${analysis.role} — Analysis Dashboard`;
    document.getElementById("dashRoleSummary").textContent = analysis.role_summary || "";
    document.getElementById("dashFileTag").textContent = `File: ${analysis.metrics.filename}`;
    document.getElementById("dashSourceTag").textContent = `Engine: ${analysis.nlp_engine || analysis.metrics.source_type}`;
    document.getElementById("dashCosineTag").textContent = `TF-IDF Cosine: ${analysis.score_breakdown.raw_cosine_similarity}`;

    // Score Card Tone & Circular Progress Ring
    const score = Number(analysis.overall_score) || 0;
    const tone = analysis.verdict_tone || "primary";
    if (scoreCard) {
      scoreCard.className = `score-card tone-${tone}`;
    }
    const scoreText = document.getElementById("dashScoreValue");
    const verdictEl = document.getElementById("dashVerdict");
    if (scoreText) scoreText.textContent = `${score}%`;
    if (verdictEl) verdictEl.textContent = analysis.verdict;

    const scoreRing = document.getElementById("scoreRingProgress");
    if (scoreRing) {
      const radius = 68;
      const circumference = 2 * Math.PI * radius;
      scoreRing.style.strokeDasharray = `${circumference}`;
      scoreRing.style.strokeDashoffset = `${circumference}`;
      requestAnimationFrame(() => {
        const offset = circumference - (score / 100) * circumference;
        scoreRing.style.strokeDashoffset = `${offset}`;
      });
    }

    // KPI Cards
    const reqTotal =
      analysis.skills.matched_required.length + analysis.skills.missing_required.length;
    document.getElementById("kpiReqMatch").textContent = reqTotal
      ? `${analysis.skills.matched_required.length} / ${reqTotal}`
      : `${analysis.skills.total_detected} found`;
    document.getElementById("kpiTotalSkills").textContent = String(analysis.skills.total_detected);
    document.getElementById("kpiExpLevel").textContent = analysis.experience.level;
    document.getElementById("kpiWordCount").textContent = `${analysis.metrics.word_count} words (${analysis.metrics.page_count}p)`;

    // Component Breakdown Bars
    setBar("barReqSkills", "valReqSkills", analysis.score_breakdown.required_skills_score);
    setBar("barSemantic", "valSemantic", analysis.score_breakdown.semantic_similarity_score);
    setBar("barPrefSkills", "valPrefSkills", analysis.score_breakdown.preferred_skills_score);
    setBar("barCompleteness", "valCompleteness", analysis.score_breakdown.completeness_score);

    // Top TF-IDF Keywords
    renderPills(
      "topKeywordsList",
      analysis.top_matching_keywords,
      "pill-keyword",
      "No overlapping keywords found"
    );

    // Skill Pills
    renderPills(
      "matchedRequiredPills",
      analysis.skills.matched_required,
      "pill-matched",
      "No required skills detected"
    );
    renderPills(
      "missingRequiredPills",
      analysis.skills.missing_required,
      "pill-missing",
      "All required skills matched!"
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

    // Categorized Skills
    const catContainer = document.getElementById("skillsByCategory");
    if (catContainer) {
      catContainer.innerHTML = "";
      const entries = Object.entries(analysis.skills.by_category || {});
      if (entries.length === 0) {
        const empty = document.createElement("span");
        empty.className = "meta-tag";
        empty.textContent = "No cataloged technical skills detected.";
        catContainer.appendChild(empty);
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
        const li = document.createElement("li");
        li.className = "info-item";
        const strong = document.createElement("strong");
        strong.textContent = "Education Status";
        const span = document.createElement("span");
        span.textContent = analysis.education.summary;
        li.appendChild(strong);
        li.appendChild(span);
        eduList.appendChild(li);
      } else {
        entries.forEach((edu) => {
          const li = document.createElement("li");
          li.className = "info-item";
          const strong = document.createElement("strong");
          strong.textContent = edu.title;
          const span = document.createElement("span");
          span.textContent = `Period: ${edu.period} • Grade: ${edu.grade}`;
          li.appendChild(strong);
          li.appendChild(span);
          eduList.appendChild(li);
        });
      }
    }

    // Contact & Writing Signals
    const contactGrid = document.getElementById("contactSignals");
    if (contactGrid) {
      contactGrid.innerHTML = "";
      const checks = [
        { label: "Email Address", ok: analysis.contact.has_email },
        { label: "Phone Number", ok: analysis.contact.has_phone },
        { label: "GitHub Link", ok: analysis.contact.has_github },
        { label: "LinkedIn Link", ok: analysis.contact.has_linkedin },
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
        const left = document.createElement("span");
        left.textContent = c.label;
        const right = document.createElement("span");
        right.textContent = c.ok ? "Found" : "Missing";
        div.appendChild(left);
        div.appendChild(right);
        contactGrid.appendChild(div);
      });
    }

    // Experience, Projects & Certifications
    const expList = document.getElementById("experienceList");
    if (expList) {
      expList.innerHTML = "";
      const expEntries = analysis.experience.entries || [];
      const projects = analysis.experience.projects || [];
      const certs = analysis.experience.certifications || [];

      if (expEntries.length === 0 && projects.length === 0 && certs.length === 0) {
        const li = document.createElement("li");
        li.className = "info-item";
        const strong = document.createElement("strong");
        strong.textContent = "No Experience or Project Entries Detected";
        const span = document.createElement("span");
        span.textContent = "Add clear Experience, Projects, or Certifications headings.";
        li.appendChild(strong);
        li.appendChild(span);
        expList.appendChild(li);
      } else {
        const appendItems = (items, tag) => {
          items.forEach((text) => {
            const li = document.createElement("li");
            li.className = "info-item";
            const strong = document.createElement("strong");
            strong.textContent = text;
            const span = document.createElement("span");
            span.textContent = tag;
            li.appendChild(strong);
            li.appendChild(span);
            expList.appendChild(li);
          });
        };
        appendItems(expEntries, "Work / Internship Experience");
        appendItems(projects, "Project");
        appendItems(certs, "Certification");
      }
    }

    // Extracted PDF Text Preview
    const previewEl = document.getElementById("extractedPreviewBox");
    if (previewEl) {
      previewEl.textContent = analysis.extracted_preview || "No text extracted.";
    }

    activateDashTab("overview");
    dashboardSection.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  // Tabs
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

  // Action Buttons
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
      const slug = (lastAnalysis.role || "report").toLowerCase().replace(/[^a-z0-9]+/g, "_");
      a.download = `resume_analysis_${slug}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      showToast("JSON report exported!");
    });
  }

  const copySuggestionsBtn = document.getElementById("copySuggestionsBtn");
  if (copySuggestionsBtn) {
    copySuggestionsBtn.addEventListener("click", async () => {
      if (!lastAnalysis || !lastAnalysis.suggestions) return;
      const lines = lastAnalysis.suggestions.map(
        (s, idx) => `${idx + 1}. [${s.priority}] ${s.title}\n   ${s.detail}`
      );
      const text = `AI Resume Analyzer Using AI — ${lastAnalysis.role} (${lastAnalysis.overall_score}% Match)\n\n${lines.join("\n\n")}`;
      try {
        await navigator.clipboard.writeText(text);
        showToast("Suggestions copied to clipboard!");
      } catch (_err) {
        showToast("Could not copy automatically.");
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

  updateRolePreview();
})();
