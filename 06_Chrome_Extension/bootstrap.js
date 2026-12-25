(function () {
  if (window.__naukriSaafBootstrapped) return;
  window.__naukriSaafBootstrapped = true;

window.addEventListener("error", (e) => {
  try {
    const target = document.getElementById("ov-empty") || document.body;
    const safeMsg = typeof e.message === "string" ? e.message : "Unknown error";
    const safeFile = typeof e.filename === "string" ? e.filename.split("/").pop() : "";
    const safeLine = typeof e.lineno === "number" ? e.lineno : 0;
    target.textContent =
      "Extension error: " + safeMsg + " (" + safeFile + ":" + safeLine + ")";
    target.style.color = "#F87171";
    target.classList.remove("hidden");
    const dataEl = document.getElementById("ov-data");
    if (dataEl) dataEl.classList.add("hidden");
  } catch (inner) {
    console.error("Naukri Saaf bootstrap error handler failed:", inner, "original error:", e);
  }
});

})();
