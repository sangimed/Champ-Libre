{
  const preflightButton = document.getElementById("preflight-button");
  const result = document.getElementById("preflight-result");
  const sessionForm = document.getElementById("session-form");
  const copyButton = document.getElementById("copy-report-button");
  const reportStatus = document.getElementById("report-status");
  const reportOutput = document.getElementById("report-output");
  let preflightRevision = 0;

  sessionForm.addEventListener("input", () => {
    preflightRevision += 1;
    result.hidden = true;
    result.replaceChildren();
    preflightButton.removeAttribute("aria-busy");
  });

  function showChecks(messages) {
    result.replaceChildren(...messages.map(message => {
      const item = document.createElement("li");
      item.textContent = message;
      return item;
    }));
    result.hidden = false;
  }

  preflightButton.addEventListener("click", async () => {
    if (preflightButton.hasAttribute("aria-busy") || !sessionForm.reportValidity()) return;
    const revision = ++preflightRevision;
    preflightButton.setAttribute("aria-busy", "true");
    showChecks(["Checking setup…"]);
    try {
      const { checks } = await request("/api/preflight", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Champs-Libre": "studio" },
        body: JSON.stringify(sessionPayload()),
      });
      if (revision !== preflightRevision) return;
      const issues = checks.filter(check => check.status !== "ok");
      showChecks(issues.length ? issues.map(check => check.message) : ["Setup checks passed."]);
    } catch (error) {
      if (revision === preflightRevision) showChecks([error.name === "AbortError" || error instanceof TypeError
        ? "Studio did not respond. Run the setup check again." : error.message]);
    } finally {
      if (revision === preflightRevision) preflightButton.removeAttribute("aria-busy");
    }
  });

  copyButton.addEventListener("click", async () => {
    if (copyButton.hasAttribute("aria-busy")) return;
    copyButton.setAttribute("aria-busy", "true");
    reportStatus.textContent = "Preparing report…";
    reportOutput.hidden = true;
    try {
      const { report } = await request("/api/diagnostic-report");
      try {
        await navigator.clipboard.writeText(report);
        reportStatus.textContent = "Diagnostic report copied.";
      } catch {
        reportOutput.value = report;
        reportOutput.hidden = false;
        reportOutput.focus();
        reportOutput.select();
        reportStatus.textContent = "Copy the selected report.";
      }
    } catch {
      reportStatus.textContent = "Could not load the diagnostic report. Try again.";
    } finally {
      copyButton.removeAttribute("aria-busy");
    }
  });
}
