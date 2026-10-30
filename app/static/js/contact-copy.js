/**
 * contact-copy.js
 * Handles one-click clipboard copying for contact methods (e.g. Email address)
 * on the Contact page, providing instant visual feedback across Android, iOS,
 * and desktop web browsers.
 */

export function initializeContactCopy() {
  const copyButtons = document.querySelectorAll(".comrade-contact-methods__copy-btn");
  if (!copyButtons.length) return;

  copyButtons.forEach((btn) => {
    btn.addEventListener("click", async (event) => {
      // Prevent parent link navigation (e.g. mailto: trigger) when copying
      event.preventDefault();
      event.stopPropagation();

      const textToCopy = btn.getAttribute("data-copy-text");
      if (!textToCopy) return;

      const success = await copyToClipboard(textToCopy);
      if (success) {
        showCopySuccess(btn);
      }
    });
  });
}

/**
 * Robust clipboard copy supporting modern navigator.clipboard and legacy execCommand fallback.
 */
async function copyToClipboard(text) {
  if (navigator.clipboard && window.isSecureContext) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // Fall through to execCommand if permission rejected
    }
  }

  try {
    const textArea = document.createElement("textarea");
    textArea.value = text;
    textArea.style.position = "fixed";
    textArea.style.left = "-999999px";
    textArea.style.top = "-999999px";
    textArea.setAttribute("readonly", "");
    document.body.appendChild(textArea);
    textArea.select();
    const successful = document.execCommand("copy");
    document.body.removeChild(textArea);
    return successful;
  } catch {
    return false;
  }
}

function showCopySuccess(btn) {
  btn.classList.add("copied");
  btn.setAttribute("aria-label", "Email address copied to clipboard!");

  if (btn._resetTimeout) {
    clearTimeout(btn._resetTimeout);
  }

  btn._resetTimeout = setTimeout(() => {
    btn.classList.remove("copied");
    btn.setAttribute("aria-label", "Copy email address to clipboard");
  }, 2000);
}

