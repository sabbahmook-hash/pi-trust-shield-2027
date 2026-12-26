from fastapi.responses import HTMLResponse, PlainTextResponse
from backend_api import IS_PRODUCTION, app

APP_SHARE_URL = "https://apppitrustshield2431.pinet.com"

HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Pi-Trust Shield — Verified P2P Invoice & Trust</title>
  <script src="https://sdk.minepi.com/pi-sdk.js"></script>
  <style>
    :root {
      --bg-deep: #0f071f;
      --bg-card: #190e33;
      --bg-input: #110924;
      --border: #322159;
      --purple: #6d28d9;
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
      max-width: 700px;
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
    input:focus, textarea:focus { border-color: var(--gold); }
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
    @media (max-width: 480px) { .row-2 { grid-template-columns: 1fr; } }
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
    /* Official Invoice Styling */
    .invoice-sheet {
      background: #120926;
      border: 1px solid rgba(212, 175, 55, 0.45);
      border-radius: 14px;
      padding: 16px;
      margin-bottom: 12px;
    }
    .invoice-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      border-bottom: 1px dashed rgba(212, 175, 55, 0.35);
      padding-bottom: 10px;
      margin-bottom: 12px;
      gap: 10px;
      flex-wrap: wrap;
    }
    .invoice-label {
      font-size: 11px;
      letter-spacing: 1.4px;
      text-transform: uppercase;
      color: var(--gold-light);
      font-weight: 800;
    }
    .invoice-id {
      font-size: 18px;
      font-weight: 800;
      color: #fff;
      margin-top: 2px;
    }
    .invoice-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }
    .invoice-table tr {
      border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    }
    .invoice-table td {
      padding: 8px 4px;
      vertical-align: top;
    }
    .invoice-table td.k {
      width: 36%;
      color: var(--muted);
      font-weight: 600;
    }
    .invoice-table td.v {
      color: var(--text);
      word-break: break-word;
    }
    .invoice-table a {
      color: var(--gold-light);
      text-decoration: underline;
    }
    .consent-box {
      background: rgba(212, 175, 55, 0.08);
      border: 1px solid rgba(212, 175, 55, 0.35);
      border-radius: 12px;
      padding: 12px;
      margin: 12px 0 6px;
    }
    .consent-label {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      cursor: pointer;
      font-size: 13px;
      color: #f8fafc;
      line-height: 1.5;
      margin: 0;
    }
    .consent-label input[type="checkbox"] {
      width: 18px;
      height: 18px;
      margin-top: 2px;
      flex-shrink: 0;
      accent-color: #10b981;
    }
    .copy-bar {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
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
    img.qr { max-width: 190px; display: block; }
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
    .disclaimer {
      text-align: center;
      font-size: 11px;
      color: var(--muted);
      line-height: 1.6;
      padding: 12px 10px 4px;
      border-top: 1px solid rgba(255, 255, 255, 0.08);
      margin-top: 10px;
    }
    .legal-links {
      margin-top: 8px;
      display: flex;
      justify-content: center;
      gap: 16px;
    }
    .legal-links a {
      color: var(--gold-light);
      text-decoration: underline;
    }
    /* Clean Printable PDF Invoice Mode */
    @media print {
      body { background: #fff !important; color: #0f172a !important; padding: 0; }
      .no-print, .header-card, .copy-bar, .consent-box, .action-btns, #ratingSection, details { display: none !important; }
      #dealBox { border: none !important; box-shadow: none !important; background: #fff !important; color: #0f172a !important; padding: 0 !important; }
      .invoice-sheet { background: #fff !important; border: 2px solid #0f172a !important; color: #0f172a !important; }
      .invoice-label, .invoice-id, .invoice-table td.k, .invoice-table td.v, .invoice-table a { color: #0f172a !important; }
      .disclaimer { color: #334155 !important; border-top: 1px solid #cbd5e1 !important; }
    }
  </style>
</head>
<body>
  <div class="header-card no-print">
    <div class="brand-row">
      <h2 class="brand-title">Pi-Trust Shield</h2>
      <span class="badge">__NETWORK_BADGE__</span>
    </div>
    <p class="subtitle">Verified P2P Invoice, Cryptographic SHA-256 Receipt & Seller Reputation on Pi Network</p>
    <div id="feeBanner" class="fee-banner">Loading live verification fee...</div>
    <div class="row-2">
      <button class="btn-gold" onclick="signInWithPi()">__SIGNIN_LABEL__</button>
      <button class="btn-secondary" onclick="shareApp(this)">Share App</button>
    </div>
    <div id="shareStatus" class="user-status" style="color:#34d399;"></div>
    <div id="userStatus" class="user-status">Not signed in yet.</div>
  </div>

  <div class="card no-print">
    <h3>1. Create Verified P2P Invoice</h3>
    <div id="createMsg" class="msg"></div>
    <div class="row-2">
      <div>
        <label for="seller">Seller Pi Username</label>
        <input id="seller" placeholder="@seller_username" />
      </div>
      <div>
        <label for="buyer">Buyer Pi Username</label>
        <input id="buyer" placeholder="@buyer_username" />
      </div>
    </div>
    <div class="row-2">
      <div>
        <label for="title">Item or Service Title</label>
        <input id="title" placeholder="e.g. iPhone 13 Pro 256GB" />
      </div>
      <div>
        <label for="amount">Agreed Amount (Pi)</label>
        <input id="amount" type="number" step="0.01" placeholder="e.g. 25" />
      </div>
    </div>
    <label for="specs">Item Specifications & Condition</label>
    <textarea id="specs" rows="2" placeholder="e.g. Graphite, Battery 91%, original box, no screen scratches, IMEI ends in 4821"></textarea>

    <label for="refLink">Listing / Reference Link (Optional — e.g. Fireside, Pi Chat, or Store URL)</label>
    <input id="refLink" placeholder="https://... (optional)" />

    <label for="terms">Inspection & Delivery Terms</label>
    <textarea id="terms" rows="2" placeholder="e.g. Inspect device in person; buyer confirms completion via QR code."></textarea>

    <button class="btn-primary" onclick="createDeal()">Generate Verified Invoice & SHA-256</button>
  </div>

  <div class="card no-print">
    <h3>2. Load Existing Invoice</h3>
    <div id="lookupMsg" class="msg"></div>
    <input id="lookupDealId" placeholder="Enter Invoice / Deal ID (e.g. PTS-4AA66E6F)" />
    <button class="btn-secondary" onclick="loadExistingDeal()">Load Invoice by ID</button>
  </div>

  <div class="card no-print">
    <h3>3. Check Seller Reputation</h3>
    <div id="repMsg" class="msg"></div>
    <input id="repUsername" placeholder="Enter Seller Pi Username (e.g. @username)" />
    <button class="btn-secondary" onclick="checkSellerReputation()">Check Seller Rating</button>
    <div id="repResult" class="rep-box" style="display:none;"></div>
  </div>

  <div class="card" id="dealBox" style="display:none;">
    <h3 class="no-print">4. Official Verified P2P Invoice</h3>
    <div id="statusMsg" class="msg no-print"></div>

    <div class="stepper no-print" id="stepper">
      <div class="step" id="st-draft">1. Draft</div>
      <div class="step" id="st-locked">2. Accepted & Locked</div>
      <div class="step" id="st-delivered">3. Delivered</div>
      <div class="step" id="st-completed">4. Completed</div>
    </div>

    <div id="invoiceSheet" class="invoice-sheet"></div>

    <div class="qr-wrap">
      <img id="qrImg" class="qr" alt="Invoice Verification QR" />
    </div>

    <div id="dealSellerRep" class="rep-box no-print" style="display:none; margin-bottom:12px;"></div>

    <div class="copy-bar no-print">
      <button class="btn-copy" onclick="copyText(currentDeal.deal_id, this)">Copy Invoice ID</button>
      <button class="btn-copy" onclick="copyText(currentDeal.sha256_receipt, this)">Copy SHA-256</button>
      <button class="btn-copy" onclick="copyDealSummary(this)">Copy Full Summary</button>
      <button class="btn-copy" onclick="window.print()">Print / Save PDF</button>
    </div>

    <div id="buyerConsentBox" class="consent-box no-print" style="display:none;">
      <label class="consent-label">
        <input type="checkbox" id="acceptTermsCheck" onchange="updateLockButtonState()" />
        <span><b>Buyer Acceptance:</b> I have reviewed the item specifications, agreed amount, and delivery terms above, and I accept this Verified P2P Invoice.</span>
      </label>
    </div>

    <div class="action-btns no-print">
      <button id="btnLock" class="btn-gold" onclick="lockWithVerificationFee()">Accept Terms & Lock Invoice (Pi SDK)</button>
      <button id="btnDeliver" class="btn-primary" onclick="setStatus('DELIVERY_SUBMITTED', 'Seller marked delivered')">Mark Delivery Submitted</button>
      <button id="btnComplete" class="btn-emerald" onclick="setStatus('COMPLETED', 'Buyer confirmed receipt')">Confirm Completed</button>
      <button id="btnDispute" class="btn-danger" onclick="setStatus('DISPUTE', 'Dispute opened for review')">Open Dispute</button>
    </div>

    <div id="ratingSection" class="rep-box no-print" style="display:none; margin-top:14px;">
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
        <input id="ratingComment" placeholder="Optional short review (e.g. Honest seller & exact item condition)" maxlength="280" />
        <button class="btn-gold" onclick="submitRating()">Submit Seller Rating</button>
      </div>
      <div id="ratingSaved" style="display:none;"></div>
    </div>

    <details class="no-print">
      <summary>Technical Proof (Raw JSON & Audit Trail)</summary>
      <button class="btn-copy" style="margin-top:8px;" onclick="copyText(JSON.stringify(currentDeal, null, 2), this)">Copy Full JSON</button>
      <pre><code id="dealJson"></code></pre>
    </details>
  </div>

  <div class="disclaimer">
    <b>Disclaimer:</b> Pi-Trust Shield is an independent P2P verification, invoice, and cryptographic receipt layer for Pi Network. It does not hold escrow funds, sell merchandise, or moderate external listings. Both parties are responsible for inspecting items and verifying agreement terms before accepting.
    <div class="legal-links">
      <a href="/privacy" target="_blank" rel="noopener noreferrer">Privacy Policy</a>
      <a href="/terms" target="_blank" rel="noopener noreferrer">Terms of Service</a>
    </div>
  </div>

  <script>
    const IS_SANDBOX = __IS_SANDBOX__;
    const NETWORK_NAME = IS_SANDBOX ? "Testnet" : "Mainnet";
    const APP_SHARE_URL = "__APP_SHARE_URL__";

    let currentUser = null;
    let currentDeal = null;
    let selectedStars = 5;
    let feeConfig = { lock_fee_pi: 0.88, lock_fee_usd: 0.05, pi_usd_price: null, price_source: "fallback" };

    if (window.Pi) {
      window.Pi.init({ version: "2.0", sandbox: IS_SANDBOX });
    }

    function escapeHtml(str) {
      const div = document.createElement("div");
      div.textContent = String(str || "");
      return div.innerHTML
        .replace(/"/g, String.fromCharCode(38) + "quot;")
        .replace(/'/g, String.fromCharCode(38) + "#39;");
    }

    async function shareApp(btn) {
      const shareData = {
        title: "Pi-Trust Shield",
        text: "Verify P2P invoices and seller trust on Pi Network:",
        url: APP_SHARE_URL,
      };
      const statusEl = document.getElementById("shareStatus");
      if (navigator.share) {
        try {
          await navigator.share(shareData);
          statusEl.innerText = "App link shared.";
          return;
        } catch (err) {
          if (err && err.name === "AbortError") return;
        }
      }
      await copyText(APP_SHARE_URL, btn);
      statusEl.innerText = "Link copied: " + APP_SHARE_URL;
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
        `Accept Terms & Lock Invoice (${feeConfig.lock_fee_pi} Pi ≈ $${feeConfig.lock_fee_usd})`;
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

    function updateLockButtonState() {
      if (!currentDeal) return;
      const isDraft = currentDeal.status === "DRAFT";
      const checked = document.getElementById("acceptTermsCheck").checked;
      document.getElementById("btnLock").disabled = !(isDraft && checked);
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
      const lines = [
        "Pi-Trust Shield — Verified P2P Invoice",
        `Invoice ID: ${currentDeal.deal_id}`,
        `Status: ${currentDeal.status}`,
        `Seller: ${currentDeal.seller_pi_user}`,
        `Buyer: ${currentDeal.buyer_pi_user}`,
        `Item: ${currentDeal.item_title}`,
        `Specs: ${currentDeal.item_specs || "-"}`,
        `Amount: ${currentDeal.amount_pi_testnet} Pi`,
        `Terms: ${currentDeal.delivery_terms}`,
      ];
      if (currentDeal.reference_link) {
        lines.push(`Reference: ${currentDeal.reference_link}`);
      }
      lines.push(`SHA-256: ${currentDeal.sha256_receipt}`);
      copyText(lines.join("\\n"), btn);
    }

    async function signInWithPi() {
      if (!window.Pi) {
        document.getElementById("userStatus").innerText = "Open inside Pi Browser for Pi Auth.";
        return;
      }
      try {
        const auth = await window.Pi.authenticate(["username", "payments"], (incompletePayment) => {
          console.log("Incomplete payment found:", incompletePayment);
        });
        currentUser = auth.user;
        document.getElementById("userStatus").innerText = "Signed in as @" + currentUser.username;
        const sellerInput = document.getElementById("seller");
        if (sellerInput && !sellerInput.value.trim()) {
          sellerInput.value = "@" + currentUser.username;
        }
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
        item_specs: document.getElementById("specs").value,
        reference_link: document.getElementById("refLink").value,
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
          setBoxMsg("createMsg", data.detail || "Failed to create invoice", true);
          return;
        }
        currentDeal = data;
        document.getElementById("lookupDealId").value = currentDeal.deal_id;
        showMsg("Verified invoice created successfully. Share Invoice ID with the buyer for acceptance.", false);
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
        setBoxMsg("lookupMsg", "Please enter an Invoice / Deal ID first (e.g. PTS-4AA66E6F).", true);
        return;
      }
      try {
        const res = await fetch(`/api/deals/${encodeURIComponent(rawId)}`);
        const data = await res.json();
        if (!res.ok) {
          setBoxMsg("lookupMsg", data.detail || "Invoice not found.", true);
          return;
        }
        currentDeal = data;
        setBoxMsg("lookupMsg", "Invoice loaded from database.", false);
        showMsg("Loaded invoice " + currentDeal.deal_id, false);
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
      let html = `<div><b>Seller Reputation:</b> ${escapeHtml(rep.seller_pi_user)}</div>
        <div style="margin:4px 0;">${avgText}</div>
        <div style="font-size:12px; color:#a79bc4;">Completed Deals: <b>${rep.completed_deals}</b> • Total: ${rep.total_deals} • Disputes: ${rep.disputed_deals}</div>`;
      if (rep.recent_reviews && rep.recent_reviews.length > 0) {
        html += `<div style="margin-top:8px; border-top:1px solid #322159; padding-top:6px; font-size:12px;">`;
        rep.recent_reviews.slice(0, 3).forEach(r => {
          html += `<div style="margin-bottom:4px;">★${r.stars} — <b>${escapeHtml(r.item_title)}</b>${r.comment ? `: "${escapeHtml(r.comment)}"` : ""}</div>`;
        });
        html += `</div>`;
      }
      return html;
    }

    async function checkSellerReputation() {
      setBoxMsg("repMsg", "");
      const u = (document.getElementById("repUsername").value || "").trim();
      if (!u) {
        setBoxMsg("repMsg", "Please enter a seller Pi username (e.g. @username).", true);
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

    async function lockWithVerificationFee() {
      if (!currentDeal) return;
      if (!document.getElementById("acceptTermsCheck").checked) {
        showMsg("Please check the Buyer Acceptance box first to confirm you accept all terms.", true);
        return;
      }
      if (!window.Pi || !currentUser) {
        showMsg("Please sign in with Pi first.", true);
        return;
      }
      const feeAmount = feeConfig.lock_fee_pi || 0.88;
      showMsg(`Starting ${NETWORK_NAME} payment approval (${feeAmount} Pi)...`, false);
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
            const actor = currentUser ? "@" + currentUser.username : currentDeal.buyer_pi_user;
            await setStatus(
              "LOCKED_TERMS",
              `Buyer (${actor}) accepted terms & locked invoice on ${NETWORK_NAME} (${feeAmount} Pi fee)`,
              paymentId,
              actor,
              true
            );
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

    async function setStatus(nextStatus, note, paymentId = null, actor = "", acceptedTerms = false) {
      if (!currentDeal) return;
      const res = await fetch(`/api/deals/${currentDeal.deal_id}/transition`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          next_status: nextStatus,
          note,
          pi_payment_id: paymentId,
          actor_pi_user: actor || (currentUser ? "@" + currentUser.username : ""),
          buyer_accepted_terms: acceptedTerms,
        }),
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

      const createdDate = currentDeal.created_at ? currentDeal.created_at.replace("T", " ").slice(0, 19) + " UTC" : "";
      const refRaw = (currentDeal.reference_link || "").trim();
      const refHtml = refRaw
        ? (/^https?:\\/\\//i.test(refRaw)
            ? `<a href="${escapeHtml(refRaw)}" target="_blank" rel="noopener noreferrer">${escapeHtml(refRaw)}</a>`
            : escapeHtml(refRaw))
        : "<span style='color:#6b5f87;'>Not provided</span>";

      const acc = currentDeal.buyer_acceptance;
      const acceptanceHtml = acc && acc.accepted
        ? `<span style="color:#34d399; font-weight:700;">Accepted by ${escapeHtml(acc.accepted_by)} at ${escapeHtml((acc.accepted_at || "").replace("T", " ").slice(0, 19))} UTC</span>`
        : `<span style="color:#f5d061;">Pending buyer acceptance</span>`;

      document.getElementById("invoiceSheet").innerHTML = `
        <div class="invoice-header">
          <div>
            <div class="invoice-label">Pi-Trust Shield • Verified P2P Invoice</div>
            <div class="invoice-id">${escapeHtml(currentDeal.deal_id)}</div>
          </div>
          <div style="text-align:right;">
            <span class="badge">${escapeHtml(currentDeal.status)}</span>
            <div style="font-size:11px; color:#a79bc4; margin-top:4px;">${escapeHtml(createdDate)}</div>
          </div>
        </div>
        <table class="invoice-table">
          <tr><td class="k">Seller</td><td class="v"><b>${escapeHtml(currentDeal.seller_pi_user)}</b></td></tr>
          <tr><td class="k">Buyer</td><td class="v"><b>${escapeHtml(currentDeal.buyer_pi_user)}</b></td></tr>
          <tr><td class="k">Item / Service</td><td class="v"><b>${escapeHtml(currentDeal.item_title)}</b></td></tr>
          <tr><td class="k">Specifications</td><td class="v">${escapeHtml(currentDeal.item_specs || "Not specified")}</td></tr>
          <tr><td class="k">Agreed Amount</td><td class="v"><b>${escapeHtml(currentDeal.amount_pi_testnet)} Pi</b></td></tr>
          <tr><td class="k">Delivery Terms</td><td class="v">${escapeHtml(currentDeal.delivery_terms)}</td></tr>
          <tr><td class="k">Reference Link</td><td class="v">${refHtml}</td></tr>
          <tr><td class="k">Buyer Consent</td><td class="v">${acceptanceHtml}</td></tr>
          <tr><td class="k">SHA-256 Proof</td><td class="v" style="font-family:monospace; font-size:11px;">${escapeHtml(currentDeal.sha256_receipt)}</td></tr>
        </table>
      `;

      document.getElementById("qrImg").src = `/api/deals/${currentDeal.deal_id}/qr.png?t=${Date.now()}`;
      document.getElementById("dealJson").innerText = JSON.stringify(currentDeal, null, 2);

      const st = currentDeal.status;
      const consentBox = document.getElementById("buyerConsentBox");
      const checkEl = document.getElementById("acceptTermsCheck");
      if (st === "DRAFT") {
        consentBox.style.display = "block";
        checkEl.checked = false;
      } else {
        consentBox.style.display = "none";
      }
      updateLockButtonState();

      document.getElementById("btnDeliver").disabled = (st !== "LOCKED_TERMS");
      document.getElementById("btnComplete").disabled = (st !== "DELIVERY_SUBMITTED");
      document.getElementById("btnDispute").disabled = !(st === "LOCKED_TERMS" || st === "DELIVERY_SUBMITTED");

      const ratingSec = document.getElementById("ratingSection");
      if (st === "COMPLETED") {
        ratingSec.style.display = "block";
        if (currentDeal.rating) {
          document.getElementById("ratingForm").style.display = "none";
          const saved = document.getElementById("ratingSaved");
          saved.style.display = "block";
          saved.innerHTML = `<div class="stars-display">${"★".repeat(currentDeal.rating.stars)}${"☆".repeat(5 - currentDeal.rating.stars)}</div>
            <div>Rated <b>${currentDeal.rating.stars}/5</b>${currentDeal.rating.comment ? ` — "${escapeHtml(currentDeal.rating.comment)}"` : ""}</div>`;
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

LEGAL_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>__TITLE__ — Pi-Trust Shield</title>
  <style>
    body {
      font-family: system-ui, -apple-system, sans-serif;
      max-width: 680px;
      margin: 0 auto;
      padding: 24px 16px;
      background: #0f071f;
      color: #f8fafc;
      line-height: 1.7;
    }
    .box {
      background: #190e33;
      border: 1px solid #322159;
      border-radius: 16px;
      padding: 20px;
    }
    h1 { margin: 0 0 12px; font-size: 22px; color: #f5d061; }
    ul { padding-left: 20px; }
    a { color: #f5d061; }
  </style>
</head>
<body>
  <div class="box">
    <h1>__TITLE__</h1>
    __BODY__
    <p><a href="/">Back to Pi-Trust Shield</a></p>
  </div>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    html = (
        HTML_TEMPLATE
        .replace("__IS_SANDBOX__", "false" if IS_PRODUCTION else "true")
        .replace("__NETWORK_BADGE__", "Mainnet • Live" if IS_PRODUCTION else "Staging • Testnet")
        .replace("__SIGNIN_LABEL__", "Sign in with Pi" if IS_PRODUCTION else "Sign in with Pi (Sandbox)")
        .replace("__APP_SHARE_URL__", APP_SHARE_URL)
    )
    return html


@app.get("/privacy", response_class=HTMLResponse)
def privacy_policy():
    body = """
    <ul>
      <li>We collect only what is needed to run the app: Pi username (when signed in), invoice fields you submit, and payment/verification IDs.</li>
      <li>We do not sell your data or share it for third-party advertising.</li>
      <li>Records are used to generate SHA-256 receipts, display seller reputation, and prevent abuse.</li>
    </ul>
    """
    return LEGAL_PAGE.replace("__TITLE__", "Privacy Policy").replace("__BODY__", body)


@app.get("/terms", response_class=HTMLResponse)
def terms_of_service():
    body = """
    <ul>
      <li>Pi-Trust Shield is a P2P invoice, SHA-256 receipt, and reputation tool. It does not hold escrow funds or sell items.</li>
      <li>Any verification fee supports service operation and integrity checks.</li>
      <li>Buyers and sellers are responsible for inspecting items and agreeing on delivery terms before accepting.</li>
      <li>Fraudulent or unlawful use is prohibited.</li>
    </ul>
    """
    return LEGAL_PAGE.replace("__TITLE__", "Terms of Service").replace("__BODY__", body)


@app.get("/validation-key.txt", response_class=PlainTextResponse)
def validation_key():
    if IS_PRODUCTION:
        return "d22cddc410226b1ff9906ab9ccf6f040a6f9325bd86f79a986b6af5f702dfecfc8c5898c0a0eceb2b579750eb2063e1e399f005a560c558c6bc14df93ee8f96f"
    return "da2fa51f092589c2e66f6931ab30a21ae1337f9b05b6dbfa353559c4f43d2086e41ff6654c1a27ffbb1e35a2330cd03b8a83af7daee1e0c6cc75c62f04d0c3bd"
