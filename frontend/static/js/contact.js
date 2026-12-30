/* ==========================================================================
   Contact Page — SQLite Form Submission & FAQ Accordion
   ========================================================================== */

(function () {
  const form = document.getElementById("contactForm");
  const alertBox = document.getElementById("contactAlert");
  const submitBtn = document.getElementById("contactSubmitBtn");
  const spinner = document.getElementById("contactSpinner");
  const submitText = document.getElementById("contactSubmitText");
  const storedCountEl = document.getElementById("storedMsgCount");

  function showAlert(msg, type = "danger") {
    if (!alertBox) return;
    alertBox.textContent = msg;
    alertBox.className = `alert alert-${type}`;
  }

  if (form) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      alertBox.classList.add("hidden");

      const payload = {
        name: document.getElementById("contactName").value.trim(),
        email: document.getElementById("contactEmail").value.trim(),
        subject: document.getElementById("contactSubject").value.trim(),
        message: document.getElementById("contactMessage").value.trim(),
      };

      if (payload.name.length < 2) {
        showAlert("Please enter your full name (at least 2 characters).", "danger");
        return;
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(payload.email)) {
        showAlert("Please enter a valid email address.", "danger");
        return;
      }
      if (payload.subject.length < 3) {
        showAlert("Please enter a subject line.", "danger");
        return;
      }
      if (payload.message.length < 10) {
        showAlert("Please write a message of at least 10 characters.", "danger");
        return;
      }

      submitBtn.disabled = true;
      spinner.classList.remove("hidden");
      submitText.textContent = "Sending...";

      try {
        const res = await fetch("/api/contact", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok || data.error) {
          showAlert(data.error || "Could not submit your message.", "danger");
          return;
        }
        showAlert(data.message || "Message saved successfully!", "success");
        form.reset();
        if (storedCountEl) {
          const prev = parseInt(storedCountEl.textContent || "0", 10);
          storedCountEl.textContent = String(prev + 1);
        }
        window.showToast("Message submitted and saved to SQLite!");
      } catch (_err) {
        showAlert("Network error. Please ensure the Flask server is running.", "danger");
      } finally {
        submitBtn.disabled = false;
        spinner.classList.add("hidden");
        submitText.textContent = "Send Message";
      }
    });
  }

  // FAQ Accordion
  document.querySelectorAll(".faq-trigger").forEach((trigger) => {
    trigger.addEventListener("click", () => {
      const item = trigger.closest(".faq-item");
      const isOpen = item.classList.toggle("open");
      trigger.setAttribute("aria-expanded", String(isOpen));
    });
  });
})();
