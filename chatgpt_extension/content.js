(() => {
  const ECOCHAT_INGEST_URL = "http://localhost:5200/api/ingest";
  let lastSentKey = "";
  let checkTimer = null;

  function showToast(msg) {
    let el = document.getElementById("ecochat-sync-toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "ecochat-sync-toast";
      el.style.cssText =
        "position:fixed;bottom:20px;right:20px;z-index:999999;background:#059669;color:#fff;" +
        "padding:10px 16px;border-radius:12px;font-family:sans-serif;font-size:13px;font-weight:600;" +
        "box-shadow:0 8px 24px rgba(5,150,105,0.35);transition:opacity 0.3s;";
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.style.opacity = "1";
    setTimeout(() => { el.style.opacity = "0"; }, 4000);
  }

  function isStreaming() {
    // ChatGPT shows a stop-streaming button while generating
    return Boolean(document.querySelector('button[data-testid="stop-button"], button[aria-label*="Stop"]'));
  }

  function scanLatestTurn() {
    if (isStreaming()) return;
    const userMsgs = document.querySelectorAll('[data-message-author-role="user"]');
    const assistantMsgs = document.querySelectorAll('[data-message-author-role="assistant"]');
    if (!userMsgs.length || !assistantMsgs.length) return;

    const latestUser = userMsgs[userMsgs.length - 1].innerText.trim();
    const latestAssistant = assistantMsgs[assistantMsgs.length - 1].innerText.trim();
    if (!latestUser || !latestAssistant) return;

    const key = latestUser + "::" + latestAssistant.slice(0, 80);
    if (key === lastSentKey) return;
    lastSentKey = key;

    showToast("🌿 EcoChat: Sending to Multi-AI & rendering both videos...");
    fetch(ECOCHAT_INGEST_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query: latestUser,
        chatgpt_answer: latestAssistant
      })
    })
      .then((r) => r.json())
      .then((data) => {
        showToast("🎬 EcoChat Ready! Both videos added (" + (data.verdict?.winner || "Done") + ")");
      })
      .catch((err) => {
        console.warn("EcoChat sync error:", err);
      });
  }

  // Poll gently every 2.5s when tab is active to detect newly finished ChatGPT turns
  checkTimer = setInterval(scanLatestTurn, 2500);
  console.log("🌿 EcoChat Auto-Sync extension active on ChatGPT.");
})();
