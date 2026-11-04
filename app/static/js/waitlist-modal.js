/**
 * waitlist-modal.js
 * Controls the early-access waitlist dialog and AJAX submission pipeline.
 * Adheres strictly to vanilla ES Modules (no build step / npm).
 */

export function initializeWaitlistModal() {
  const modal = document.getElementById("comradeWaitlistModal");
  const modalForm = document.getElementById("comradeWaitlistForm");
  const pageForm = document.getElementById("comradeWaitlistPageForm");

  // Wire modal open/close if modal exists in DOM
  if (modal) {
    setupModalTriggers(modal);
  }

  // Wire form handlers
  if (modalForm) {
    setupFormSubmission(
      modalForm,
      document.getElementById("waitlistFormView"),
      document.getElementById("waitlistSuccessView"),
      document.getElementById("waitlistAlert"),
      document.getElementById("waitlistSubmitBtn")
    );
  }

  if (pageForm) {
    setupFormSubmission(
      pageForm,
      document.getElementById("waitlistPageFormView"),
      document.getElementById("waitlistPageSuccessView"),
      document.getElementById("waitlistPageAlert"),
      document.getElementById("waitlistPageSubmitBtn")
    );
  }
}

/**
 * Connects open and close triggers for the global waitlist modal dialog.
 */
function setupModalTriggers(modal) {
  const openButtons = document.querySelectorAll("[data-open-waitlist], .comrade-waitlist-trigger");
  const closeElements = modal.querySelectorAll("[data-close-waitlist]");

  function openModal(event) {
    if (event) event.preventDefault();
    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";

    // Auto-focus the name field
    const nameInput = modal.querySelector("#waitlistName");
    if (nameInput) {
      requestAnimationFrame(() => nameInput.focus({ preventScroll: true }));
    }
  }

  function closeModal() {
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
  }

  openButtons.forEach((btn) => {
    btn.addEventListener("click", openModal);
  });

  closeElements.forEach((el) => {
    el.addEventListener("click", (e) => {
      e.preventDefault();
      closeModal();
    });
  });

  // Close on Escape key press
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && modal.classList.contains("is-open")) {
      closeModal();
    }
  });
}

/**
 * Connects AJAX submission and error/success rendering for waitlist forms.
 */
function setupFormSubmission(form, formView, successView, alertBox, submitBtn) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    // Clear existing error states
    clearErrors(form, alertBox);

    const formData = new FormData(form);
    const csrfToken =
      formData.get("csrf_token") ||
      document.querySelector('meta[name="csrf-token"]')?.content ||
      "";

    const payload = {
      csrf_token: csrfToken,
      website: formData.get("website") || "",
      name: (formData.get("name") || "").toString().trim(),
      email: (formData.get("email") || "").toString().trim(),
      phone: (formData.get("phone") || "").toString().trim(),
      message: (formData.get("message") || "").toString().trim(),
    };

    // Client-side quick check
    let hasClientErrors = false;
    if (!payload.name) {
      showFieldError(form, "name", "Full name is required.");
      hasClientErrors = true;
    }

    if (!payload.email) {
      showFieldError(form, "email", "Email address is required.");
      hasClientErrors = true;
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(payload.email)) {
      showFieldError(form, "email", "Please enter a valid email address.");
      hasClientErrors = true;
    }

    if (hasClientErrors) return;

    // Set loading state
    setLoading(submitBtn, true);

    try {
      const response = await fetch(form.action, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
          "Accept": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json().catch(() => ({}));

      if (response.ok && data.success) {
        // Transition to success view
        if (formView && successView) {
          formView.hidden = true;
          successView.hidden = false;
        }
        form.reset();
      } else {
        // Handle server-side errors
        if (data.fields) {
          Object.entries(data.fields).forEach(([fieldName, message]) => {
            showFieldError(form, fieldName, message);
          });
        }

        const generalMsg =
          data.error ||
          "Could not submit waitlist application. Please check your connection and try again.";
        showAlert(alertBox, generalMsg, "error");
      }
    } catch {
      showAlert(
        alertBox,
        "Network error. Please check your internet connection and try again.",
        "error"
      );
    } finally {
      setLoading(submitBtn, false);
    }
  });
}

function showFieldError(form, fieldName, message) {
  const errorEl = form.querySelector(`[data-error-for="${fieldName}"]`);
  const inputEl = form.querySelector(`[name="${fieldName}"]`);

  if (errorEl) {
    errorEl.textContent = message;
  }
  if (inputEl) {
    inputEl.classList.add("has-error");
  }
}

function clearErrors(form, alertBox) {
  const errorEls = form.querySelectorAll("[data-error-for]");
  const inputEls = form.querySelectorAll(".has-error");

  errorEls.forEach((el) => (el.textContent = ""));
  inputEls.forEach((el) => el.classList.remove("has-error"));

  if (alertBox) {
    alertBox.textContent = "";
    alertBox.className = "comrade-waitlist-alert";
  }
}

function showAlert(alertBox, message, type) {
  if (!alertBox) return;
  alertBox.textContent = message;
  alertBox.className = `comrade-waitlist-alert is-${type}`;
}

function setLoading(submitBtn, isLoading) {
  if (!submitBtn) return;
  submitBtn.disabled = isLoading;
  if (isLoading) {
    submitBtn.classList.add("is-loading");
  } else {
    submitBtn.classList.remove("is-loading");
  }
}
