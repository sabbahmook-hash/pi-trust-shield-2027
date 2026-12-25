from fastapi.responses import HTMLResponse, PlainTextResponse
from backend_api import app

HTML_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Pi-Trust Shield — Verified P2P Trust</title>
  <script src="https://sdk.minepi.com/pi-sdk.js"></script>
  <style>
    :root {
      --bg-deep: #0f071f;
      --bg-card: #190e33;
      --bg-input: #110924;
      --border: #322159;
      --purple: #6d28d9;
      --purple-light: #8b5cf6;
      --gold: #d4af37;
      --gold-light: #f5d061;
      --emerald: #10b981;
      --danger: #ef4444;
      --text: #f8fafc;
      --muted: #a79bc4;
    }
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      max-width: 680px;
      margin: 0 auto;
      padding: 18px 14px 40px;
      background: radial-gradient(circle at top, #24114a 0%, var(--bg-deep) 65%);
      color: var(--text);
      min-height: 100vh;
    }
    .header-card {
      background: linear-gradient(145deg, #26124d 0%, #150b2b 100%);
      border: 1px solid rgba(212, 175, 55, 0.35);
      border-radius: 16px;
      padding: 20px;
      margin-bottom: 16px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    .brand-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }
    .brand-title {
      margin: 0;
      font-size: 22px;
      font-weight: 800;
      background: linear-gradient(90deg, #fff 0%, var(--gold-light) 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      letter-spacing: 0.3px;
    }
    .badge {
      font-size: 11px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      background: rgba(16, 185, 129, 0.15);
      color: #34d399;
      border: 1px solid rgba(16, 185, 129, 0.4);
    }
    .subtitle {
      margin: 6px 0 12px;
      font-size: 13px;
      color: var(--muted);
    }
    .fee-banner {
      font-size: 12px;
      color: var(--gold-light);
      background: rgba(212, 175, 55, 0.1);
      border: 1px solid rgba(212, 175, 55, 0.25);
      border-radius: 10px;
      padding: 8px 12px;
      margin-bottom: 12px;
    }
    .card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 18px;
      margin-bottom: 16px;
      box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
    }
    .card h3 {
      margin: 0 0 12px;
      font-size: 16px;
      color: var(--gold-light);
      display: flex;
      align-items: center;
      gap: 8px;
    }
    label {
      display: block;
      font-size: 12px;
      color: var(--muted);
      margin-top: 8px;
      margin-bottom: 4px;
      font-weight: 600;
    }
    input, textarea {
      width: 100%;
      padding: 11px 12px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg-input);
      color: var(--text);
      font-size: 14px;
      outline: none;
    }
    input:focus, textarea:focus {
      border-color: var(--gold);
    }
    button {
      width: 100%;
      padding: 12px 14px;
      margin-top: 10px;
      border-radius: 10px;
      border: none;
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
      transition: transform 0.12s ease, opacity 0.15s ease;
    }
    button:active { transform: scale(0.99); }
    .btn-primary {
      background: linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%);
      color: #fff;
      border: 1px solid rgba(212, 175, 55, 0.35);
    }
    .btn-gold {
      background: linear-gradient(135deg, var(--gold) 0%, #b88a1e 100%);
      color: #140924;
    }
    .btn-emerald {
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      color: #fff;
    }
    .btn-secondary {
      background: #2b1d4d;
      color: #e2e8f0;
      border: 1px solid #453175;
    }
    .btn-danger {
      background: rgba(239, 68, 68, 0.15);
      color: #fca5a5;
      border: 1px solid rgba(239, 68, 68, 0.45);
    }
    button:disabled {
      background: #23193b !important;
      color: #6b5f87 !important;
      border-color: #2e224a !important;
      cursor: not-allowed;
      opacity: 0.65;
    }
    .row-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }
    @media (max-width: 480px) {
      .row-2 { grid-template-columns: 1fr; }
    }
    .msg {
      padding: 10px 12px;
      border-radius: 10px;
      margin-bottom: 10px;
      font-size: 13px;
      display: none;
    }
    .msg.error {
      background: rgba(239, 68, 68, 0.16);
      color: #fecaca;
      border: 1px solid rgba(239, 68, 68, 0.4);
      display: block;
    }
    .msg.ok {
      background: rgba(16, 185, 129, 0.16);
      color: #a7f3d0;
      border: 1px solid rgba(16, 185, 129, 0.4);
      display: block;
    }
    .user-status {
      font-size: 13px;
      color: var(--muted);
      margin-top: 8px;
    }
    .stepper {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 6px;
      margin: 12px 0 16px;
    }
    .step {
      text-align: center;
      padding: 7px 4px;
      border-radius: 8px;
      font-size: 11px;
      font-weight: 700;
      background: #120926;
      color: #6b5f87;
      border: 1px solid #2b1d4d;
    }
    .step.active {
      background: rgba(212, 175, 55, 0.18);
      color: var(--gold-light);
      border-color: var(--gold);
    }
    .step.done {
      background: rgba(16, 185, 129, 0.18);
      color: #34d399;
      border-color: var(--emerald);
    }
    .step.dispute {
      background: rgba(239, 68, 68, 0.2);
      color: #fca5a5;
      border-color: var(--danger);
    }
    .summary-grid {
      background: #120926;
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px;
      font-size: 13px;
      line-height: 1.7;
      margin-bottom: 12px;
    }
    .summary-grid b { color: var(--gold-light); }
    .copy-bar {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin: 10px 0 14px;
    }
    .btn-copy {
      margin-top: 0;
      padding: 9px 8px;
      font-size: 12px;
      background: #241645;
      color: var(--gold-light);
      border: 1px solid rgba(212, 175, 55, 0.35);
    }
    .qr-wrap {
      background: #fff;
      border-radius: 14px;
      padding: 12px;
      width: fit-content;
      margin: 12px auto;
    }
    img.qr {
      max-width: 200px;
      display: block;
    }
    .rep-box {
      background: #120926;
      border: 1px solid rgba(212, 175, 55, 0.28);
      border-radius: 12px;
      padding: 12px;
      margin-top: 10px;
      font-size: 13px;
    }
    .stars-display {
      color: var(--gold-light);
      font-size: 16px;
      letter-spacing: 2px;
    }
    .star-picker {
      display: flex;
      gap: 8px;
      margin: 8px 0 10px;
      justify-content: center;
    }
    .star-btn {
      width: auto;
      margin: 0;
      padding: 8px 14px;
      font-size: 20px;
      background: #120926;
      color: #5b4d7a;
      border: 1px solid var(--border);
      border-radius: 10px;
    }
    .star-btn.selected {
      color: var(--gold-light);
      border-color: var(--gold);
      background: rgba(212, 175, 55, 0.15);
    }
    details {
      margin-top: 14px;
      background: #120926;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
    }
    summary {
      cursor: pointer;
      font-size: 13px;
      font-weight: 600;
      color: var(--muted);
    }
    code {
      display: block;
      background: #090414;
      color: #cbd5e1;
      padding: 10px;
      border-radius: 8px;
      overflow-x: auto;
      font-size: 11px;
      margin-top: 8px;
    }
  </style>
</head>
<body>
  <div class="header-card">
    <div class="brand-row">
      <h2 class="brand-title">Pi-Trust Shield</h2>
      <span class="badge">Staging • Testnet</span>
    </div>
    <p class="subtitle">Verified P2P Agreement, SHA-256 Receipt & Seller Reputation on Pi Network</p>
    <div id="feeBanner" class="fee-banner">Loading live verification fee...</div>
    <button class="btn-gold" onclick="signInWithPi()">Sign in with Pi (Sandbox)</button>
    <div id="userStatus" class="user-status">Not signed in yet.</div>
  </div>

  <div class="card">
    <h3>1. Create Verified Agreement</h3>
    <div id="createMsg" class="msg"></div>
    <div class="row-2">
      <div>
        <label for="seller">Seller Pi Username</label>
        <input id="seller" value="@mook78mook" placeholder="@seller" />
      </div>
      <div>
        <label for="buyer">Buyer Pi Username</label>
        <input id="buyer" value="@buyer_demo" placeholder="@buyer" />
      </div>
    </div>
    <div class="row-2">
      <div>
        <label for="title">Item or Service Title</label>
        <input id="title" value="Used Phone - Local P2P Check" />
      </div>
      <div>
        <label for="amount">Agreed Amount (Pi)</label>
        <input id="amount" type="number" step="0.01" value="2.5" />
      </div>
    </div>
    <label for="terms">Inspection & Delivery Terms</label>
    <textarea id="terms" rows="2">Inspect screen and battery in person; confirm receipt via QR.</textarea>
    <button class="btn-primary" onclick="createDeal()">Create Deal & Generate SHA-256</button>
  </div>

  <div class="card">
    <h3>2. Load Existing Deal</h3>
    <div id="lookupMsg" class="msg"></div>
    <input id="lookupDealId" placeholder="Enter Deal ID (e.g. PTS-4AA66E6F)" />
    <button class="btn-secondary" onclick="loadExistingDeal()">Load Deal by ID</button>
  </div>

  <div class="card">
    <h3>3. Check Seller Reputation</h3>
    <div id="repMsg" class="msg"></div>
    <input id="repUsername" placeholder="Enter Seller Pi Username (e.g. @mook78mook)" />
    <button class="btn-secondary" onclick="checkSellerReputation()">Check Seller Rating</button>
    <div id="repResult" class="rep-box" style="display:none;"></div>
  </div>

  <div class="card" id="dealBox" style="display:none;">
    <h3>4. Deal Status & Cryptographic Receipt</h3>
    <div id="statusMsg" class="msg"></div>

    <div class="stepper" id="stepper">
      <div class="step" id="st-draft">1. Draft</div>
      <div class="step" id="st-locked">2. Locked</div>
      <div class="step" id="st-delivered">3. Delivered</div>
      <div class="step" id="st-completed">4. Completed</div>
    </div>

    <div id="dealSummary" class="summary-grid"></div>
    <div id="dealSellerRep" class="rep-box" style="display:none; margin-bottom:12px;"></div>

    <div class="copy-bar">
      <button class="btn-copy" onclick="copyText(currentDeal.deal_id, this)">Copy Deal ID</button>
      <button class="btn-copy" onclick="copyText(currentDeal.sha256_receipt, this)">Copy SHA-256</button>
      <button class="btn-copy" onclick="copyDealSummary(this)">Copy Summary</button>
    </div>

    <div class="qr-wrap">
      <img id="qrImg" class="qr" alt="Receipt QR" />
    </div>

    <button id="btnLock" class="btn-gold" onclick="lockWithTestnetFee()">Lock Terms + Verification Fee (Pi SDK)</button>
    <button id="btnDeliver" class="btn-primary" onclick="setStatus('DELIVERY_SUBMITTED', 'Seller marked delivered')">Mark Delivery Submitted</button>
    <button id="btnComplete" class="btn-emerald" onclick="setStatus('COMPLETED', 'Buyer confirmed receipt')">Confirm Completed</button>
    <button id="btnDispute" class="btn-danger" onclick="setStatus('DISPUTE', 'Dispute opened for review')">Open Dispute</button>

    <div id="ratingSection" class="rep-box" style="display:none; margin-top:14px;">
      <div style="font-weight:700; color:#f5d061; margin-bottom:6px;">Rate Seller (1 to 5 Stars)</div>
      <div id="ratingMsg" class="msg"></div>
      <div id="ratingForm">
        <div class="star-picker">
          <button type="button" class="star-btn" onclick="selectStars(1)">★</button>
          <button type="button" class="star-btn" onclick="selectStars(2)">★</button>
          <button type="button" class="star-btn" onclick="selectStars(3)">★</button>
          <button type="button" class="star-btn" onclick="selectStars(4)">★</button>
          <button type="button" class="star-btn" onclick="selectStars(5)">★</button>
        </div>
        <input id="ratingComment" placeholder="Optional short review (e.g. Fast & honest delivery)" maxlength="280" />
        <button class="btn-gold" onclick="submitRating()">Submit Seller Rating</button>
      </div>
      <div id="ratingSaved" style="display:none;"></div>
    </div>

    <details>
      <summary>Technical Proof (Raw JSON & Events)</summary>
      <button class="btn-copy" style="margin-top:8px;" onclick="copyText(JSON.stringify(currentDeal, null, 2), this)">Copy Full JSON</button>
      <pre><code id="dealJson"></code></pre>
    </details>
  </div>

  <script>
    let currentUser = null;
    let currentDeal = null;
    let selectedStars = 5;
    let feeConfig = { lock_fee_pi: 0.25, lock_fee_usd: 0.20, pi_usd_price: null, price_source: "fallback" };

    if (window.Pi) {
      window.Pi.init({ version: "2.0", sandbox: true });
    }

    async function loadFeeConfig() {
      try {
        const res = await fetch("/api/config");
        if (res.ok) {
          feeConfig = await res.json();
        }
      } catch (e) {}
      const priceText = feeConfig.pi_usd_price
        ? ` • 1 Pi ≈ $${feeConfig.pi_usd_price} (${feeConfig.price_source}, auto-updated every 12h)`
        : " • Auto-pricing enabled (12h refresh)";
      document.getElementById("feeBanner").innerText =
        `Verification Fee: ${feeConfig.lock_fee_pi} Pi (~$${feeConfig.lock_fee_usd})${priceText}`;
      document.getElementById("btnLock").innerText =
        `Lock Terms + Fee (${feeConfig.lock_fee_pi} Pi ≈ $${feeConfig.lock_fee_usd})`;
    }
    loadFeeConfig();

    function setBoxMsg(elementId, text, isError = false) {
      const el = document.getElementById(elementId);
      if (!text) {
        el.className = "msg";
        el.innerText = "";
        return;
      }
      el.className = isError ? "msg error" : "msg ok";
      el.innerText = text;
    }

    function showMsg(text, isError = false) {
      setBoxMsg("statusMsg", text, isError);
    }

    async function copyText(text, btn) {
      const original = btn.innerText;
      let ok = false;
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(text);
          ok = true;
        }
      } catch (e) {}
      if (!ok) {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.focus();
        ta.select();
        try { ok = document.execCommand("copy"); } catch (e) {}
        document.body.removeChild(ta);
      }
      btn.innerText = ok ? "Copied ✓" : "Copy Failed";
      setTimeout(() => { btn.innerText = original; }, 1600);
    }

    function copyDealSummary(btn) {
      if (!currentDeal) return;
      const summary = [
        "Pi-Trust Shield — Verified P2P Receipt",
        `Deal ID: ${currentDeal.deal_id}`,
        `Status: ${currentDeal.status}`,
        `Seller: ${currentDeal.seller_pi_user}`,
        `Buyer: ${currentDeal.buyer_pi_user}`,
        `Item: ${currentDeal.item_title}`,
        `Amount: ${currentDeal.amount_pi_testnet} Pi`,
        `Terms: ${currentDeal.delivery_terms}`,
        `SHA-256: ${currentDeal.sha256_receipt}`
      ].join("\\n");
      copyText(summary, btn);
    }

    async function signInWithPi() {
      if (!window.Pi) {
        document.getElementById("userStatus").innerText = "Open inside Pi Browser Sandbox for Pi Auth.";
        return;
      }
      try {
        const auth = await window.Pi.authenticate(["username", "payments"], (incompletePayment) => {
          console.log("Incomplete payment found:", incompletePayment);
        });
        currentUser = auth.user;
        document.getElementById("userStatus").innerText = "Signed in as @" + currentUser.username;
      } catch (err) {
        document.getElementById("userStatus").innerText = "Auth error: " + (err.message || err);
      }
    }

    async function createDeal() {
      setBoxMsg("createMsg", "");
      showMsg("");
      const body = {
        seller_pi_user: document.getElementById("seller").value,
        buyer_pi_user: document.getElementById("buyer").value,
        item_title: document.getElementById("title").value,
        amount_pi_testnet: parseFloat(document.getElementById("amount").value || "0"),
        delivery_terms: document.getElementById("terms").value,
      };
      try {
        const res = await fetch("/api/deals", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        });
        const data = await res.json();
        if (!res.ok) {
          setBoxMsg("createMsg", data.detail || "Failed to create deal", true);
          return;
        }
        currentDeal = data;
        document.getElementById("lookupDealId").value = currentDeal.deal_id;
        showMsg("Deal created successfully.", false);
        renderDeal();
        document.getElementById("dealBox").scrollIntoView({ behavior: "smooth" });
      } catch (err) {
        setBoxMsg("createMsg", "Network error: " + (err.message || err), true);
      }
    }

    async function loadExistingDeal() {
      setBoxMsg("lookupMsg", "");
      const rawId = (document.getElementById("lookupDealId").value || "").trim().toUpperCase();
      if (!rawId) {
        setBoxMsg("lookupMsg", "Please enter a Deal ID first (e.g. PTS-4AA66E6F).", true);
        return;
      }
      try {
        const res = await fetch(`/api/deals/${encodeURIComponent(rawId)}`);
        const data = await res.json();
        if (!res.ok) {
          setBoxMsg("lookupMsg", data.detail || "Deal not found.", true);
          return;
        }
        currentDeal = data;
        setBoxMsg("lookupMsg", "Deal loaded from database.", false);
        showMsg("Loaded deal " + currentDeal.deal_id, false);
        renderDeal();
        document.getElementById("dealBox").scrollIntoView({ behavior: "smooth" });
      } catch (err) {
        setBoxMsg("lookupMsg", "Network error: " + (err.message || err), true);
      }
    }

    function formatReputationHtml(rep) {
      const avgText = rep.average_rating !== null
        ? `<span class="stars-display">${"★".repeat(Math.round(rep.average_rating))}${"☆".repeat(5 - Math.round(rep.average_rating))}</span> <b>${rep.average_rating} / 5</b> (${rep.rated_deals} ratings)`
        : `<span style="color:#a79bc4;">No ratings yet</span>`;
      let html = `<div><b>Seller:</b> ${rep.seller_pi_user}</div>
        <div style="margin:4px 0;">${avgText}</div>
        <div style="font-size:12px; color:#a79bc4;">Completed Deals: <b>${rep.completed_deals}</b> • Total: ${rep.total_deals} • Disputes: ${rep.disputed_deals}</div>`;
      if (rep.recent_reviews && rep.recent_reviews.length > 0) {
        html += `<div style="margin-top:8px; border-top:1px solid #322159; padding-top:6px; font-size:12px;">`;
        rep.recent_reviews.slice(0, 3).forEach(r => {
          html += `<div style="margin-bottom:4px;">★${r.stars} — <b>${r.item_title}</b>${r.comment ? `: "${r.comment}"` : ""}</div>`;
        });
        html += `</div>`;
      }
      return html;
    }

    async function checkSellerReputation() {
      setBoxMsg("repMsg", "");
      const u = (document.getElementById("repUsername").value || "").trim();
      if (!u) {
        setBoxMsg("repMsg", "Please enter a seller Pi username (e.g. @mook78mook).", true);
        return;
      }
      try {
        const res = await fetch(`/api/sellers/${encodeURIComponent(u)}/reputation`);
        const data = await res.json();
        if (!res.ok) {
          setBoxMsg("repMsg", data.detail || "Could not load reputation.", true);
          return;
        }
        const box = document.getElementById("repResult");
        box.innerHTML = formatReputationHtml(data);
        box.style.display = "block";
      } catch (err) {
        setBoxMsg("repMsg", "Network error: " + (err.message || err), true);
      }
    }

    async function loadDealSellerReputation(sellerUser) {
      const box = document.getElementById("dealSellerRep");
      if (!sellerUser) { box.style.display = "none"; return; }
      try {
        const res = await fetch(`/api/sellers/${encodeURIComponent(sellerUser)}/reputation`);
        if (!res.ok) { box.style.display = "none"; return; }
        const data = await res.json();
        box.innerHTML = formatReputationHtml(data);
        box.style.display = "block";
      } catch (e) {
        box.style.display = "none";
      }
    }

    async function lockWithTestnetFee() {
      if (!currentDeal) return;
      if (!window.Pi || !currentUser) {
        showMsg("Please click 'Sign in with Pi (Sandbox)' first.", true);
        return;
      }
      const feeAmount = feeConfig.lock_fee_pi || 0.25;
      showMsg(`Starting Testnet payment approval (${feeAmount} Pi)...`, false);
      try {
        await window.Pi.createPayment({
          amount: feeAmount,
          memo: "Pi-Trust Shield lock " + currentDeal.deal_id,
          metadata: { deal_id: currentDeal.deal_id, fee_usd: feeConfig.lock_fee_usd },
        }, {
          onReadyForServerApproval: async (paymentId) => {
            const res = await fetch("/api/payments/approve", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ payment_id: paymentId }),
            });
            if (!res.ok) {
              const err = await res.json();
              showMsg("Approval failed: " + (err.detail || res.status), true);
            }
          },
          onReadyForServerCompletion: async (paymentId, txid) => {
            const res = await fetch("/api/payments/complete", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ payment_id: paymentId, txid: txid }),
            });
            if (!res.ok) {
              const err = await res.json();
              showMsg("Completion failed: " + (err.detail || res.status), true);
              return;
            }
            await setStatus("LOCKED_TERMS", `Terms locked on Testnet (${feeAmount} Pi fee)`, paymentId);
          },
          onCancel: () => {
            showMsg("Payment was cancelled.", true);
          },
          onError: (error) => {
            showMsg("Pi SDK error: " + (error.message || error), true);
          },
        });
      } catch (err) {
        showMsg("Payment error: " + (err.message || err), true);
      }
    }

    async function setStatus(nextStatus, note, paymentId = null) {
      if (!currentDeal) return;
      const res = await fetch(`/api/deals/${currentDeal.deal_id}/transition`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ next_status: nextStatus, note, pi_payment_id: paymentId }),
      });
      const data = await res.json();
      if (!res.ok) {
        showMsg(data.detail || "Action not allowed in current state.", true);
        return;
      }
      currentDeal = data;
      showMsg("Status updated to " + currentDeal.status, false);
      renderDeal();
    }

    function selectStars(n) {
      selectedStars = n;
      const btns = document.querySelectorAll(".star-btn");
      btns.forEach((b, idx) => {
        b.classList.toggle("selected", idx < n);
      });
    }
    selectStars(5);

    async function submitRating() {
      if (!currentDeal) return;
      setBoxMsg("ratingMsg", "");
      const comment = document.getElementById("ratingComment").value || "";
      const rater = currentUser ? "@" + currentUser.username : currentDeal.buyer_pi_user;
      try {
        const res = await fetch(`/api/deals/${currentDeal.deal_id}/rate`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ stars: selectedStars, comment, rater_pi_user: rater }),
        });
        const data = await res.json();
        if (!res.ok) {
          setBoxMsg("ratingMsg", data.detail || "Could not submit rating.", true);
          return;
        }
        currentDeal = data;
        setBoxMsg("ratingMsg", "Thank you! Seller rating saved.", false);
        renderDeal();
      } catch (err) {
        setBoxMsg("ratingMsg", "Network error: " + (err.message || err), true);
      }
    }

    function updateStepper(status) {
      const order = ["DRAFT", "LOCKED_TERMS", "DELIVERY_SUBMITTED", "COMPLETED"];
      const ids = ["st-draft", "st-locked", "st-delivered", "st-completed"];
      const idx = order.indexOf(status);
      ids.forEach((id, i) => {
        const el = document.getElementById(id);
        el.className = "step";
        if (status === "DISPUTE") {
          el.classList.add(i === 3 ? "dispute" : "done");
          if (i === 3) el.innerText = "⚠ Dispute";
        } else {
          if (i === 3) el.innerText = "4. Completed";
          if (i < idx) el.classList.add("done");
          else if (i === idx) el.classList.add(status === "COMPLETED" ? "done" : "active");
        }
      });
    }

    function renderDeal() {
      document.getElementById("dealBox").style.display = "block";
      updateStepper(currentDeal.status);

      document.getElementById("dealSummary").innerHTML = `
        <div><b>Deal ID:</b> ${currentDeal.deal_id}</div>
        <div><b>Status:</b> ${currentDeal.status}</div>
        <div><b>Seller:</b> ${currentDeal.seller_pi_user}  |  <b>Buyer:</b> ${currentDeal.buyer_pi_user}</div>
        <div><b>Item:</b> ${currentDeal.item_title} (${currentDeal.amount_pi_testnet} Pi)</div>
        <div><b>Terms:</b> ${currentDeal.delivery_terms}</div>
        <div style="word-break:break-all;"><b>SHA-256:</b> ${currentDeal.sha256_receipt}</div>
      `;

      document.getElementById("qrImg").src = `/api/deals/${currentDeal.deal_id}/qr.png?t=${Date.now()}`;
      document.getElementById("dealJson").innerText = JSON.stringify(currentDeal, null, 2);

      const st = currentDeal.status;
      document.getElementById("btnLock").disabled = (st !== "DRAFT");
      document.getElementById("btnDeliver").disabled = (st !== "LOCKED_TERMS");
      document.getElementById("btnComplete").disabled = (st !== "DELIVERY_SUBMITTED");
      document.getElementById("btnDispute").disabled = !(st === "LOCKED_TERMS" || st === "DELIVERY_SUBMITTED");

      // Seller rating section
      const ratingSec = document.getElementById("ratingSection");
      if (st === "COMPLETED") {
        ratingSec.style.display = "block";
        if (currentDeal.rating) {
          document.getElementById("ratingForm").style.display = "none";
          const saved = document.getElementById("ratingSaved");
          saved.style.display = "block";
          saved.innerHTML = `<div class="stars-display">${"★".repeat(currentDeal.rating.stars)}${"☆".repeat(5 - currentDeal.rating.stars)}</div>
            <div>Rated <b>${currentDeal.rating.stars}/5</b>${currentDeal.rating.comment ? ` — "${currentDeal.rating.comment}"` : ""}</div>`;
        } else {
          document.getElementById("ratingForm").style.display = "block";
          document.getElementById("ratingSaved").style.display = "none";
        }
      } else {
        ratingSec.style.display = "none";
      }

      loadDealSellerReputation(currentDeal.seller_pi_user);
    }
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE


@app.get("/validation-key.txt", response_class=PlainTextResponse)
def validation_key():
    return "da2fa51f092589c2e66f6931ab30a21ae1337f9b05b6dbfa353559c4f43d2086e41ff6654c1a27ffbb1e35a2330cd03b8a83af7daee1e0c6cc75c62f04d0c3bd"
