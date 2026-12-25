from fastapi.responses import HTMLResponse, PlainTextResponse
from backend_api import app

HTML_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Pi-Trust Shield (Testnet)</title>
  <script src="https://sdk.minepi.com/pi-sdk.js"></script>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 680px; margin: 24px auto; padding: 0 16px; background: #f8fafc; color: #0f172a; }
    .card { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 16px; margin-bottom: 14px; }
    input, textarea, button { width: 100%; box-sizing: border-box; padding: 10px; margin-top: 6px; margin-bottom: 10px; border-radius: 8px; border: 1px solid #cbd5e1; }
    button { background: #5b21b6; color: #fff; font-weight: 600; border: none; cursor: pointer; }
    button.secondary { background: #334155; }
    button:disabled { background: #94a3b8; cursor: not-allowed; opacity: 0.65; }
    .msg { padding: 10px; border-radius: 8px; margin-bottom: 10px; font-size: 14px; display: none; }
    .msg.error { background: #fee2e2; color: #991b1b; border: 1px solid #fecaca; display: block; }
    .msg.ok { background: #dcfce7; color: #166534; border: 1px solid #bbf7d0; display: block; }
    code { display: block; background: #0f172a; color: #e2e8f0; padding: 10px; border-radius: 8px; overflow-x: auto; font-size: 12px; }
    img.qr { max-width: 220px; display: block; margin: 10px auto; }
  </style>
</head>
<body>
  <div class="card">
    <h2>Pi-Trust Shield</h2>
    <p>Local P2P Agreement & Milestone Verification (Staging / Testnet)</p>
    <button onclick="signInWithPi()">Sign in with Pi (Sandbox)</button>
    <div id="userStatus">Not signed in yet.</div>
  </div>

  <div class="card">
    <h3>1. Create Agreement</h3>
    <div id="createMsg" class="msg"></div>
    <input id="seller" value="@mook78mook" />
    <input id="buyer" value="@buyer_demo" />
    <input id="title" value="Used Phone - Local P2P Check" />
    <input id="amount" type="number" step="0.01" value="2.5" />
    <textarea id="terms" rows="2">Inspect screen and battery in person; confirm receipt via QR.</textarea>
    <button onclick="createDeal()">Create Deal & Generate SHA-256</button>
  </div>

  <div class="card">
    <h3>2. Load Existing Deal</h3>
    <div id="lookupMsg" class="msg"></div>
    <input id="lookupDealId" placeholder="Enter Deal ID (e.g. PTS-4AA66E6F)" />
    <button class="secondary" onclick="loadExistingDeal()">Load Deal by ID</button>
  </div>

  <div class="card" id="dealBox" style="display:none;">
    <h3>3. Deal Status & Receipt</h3>
    <div id="statusMsg" class="msg"></div>
    <div id="dealSummary"></div>
    <img id="qrImg" class="qr" alt="Receipt QR" />
    <button id="btnLock" onclick="lockWithTestnetFee()">Lock Terms + Testnet Fee (Pi SDK)</button>
    <button id="btnDeliver" class="secondary" onclick="setStatus('DELIVERY_SUBMITTED', 'Seller marked delivered')">Mark Delivery Submitted</button>
    <button id="btnComplete" class="secondary" onclick="setStatus('COMPLETED', 'Buyer confirmed receipt')">Confirm Completed</button>
    <button id="btnDispute" class="secondary" onclick="setStatus('DISPUTE', 'Dispute opened for review')">Open Dispute</button>
    <pre><code id="dealJson"></code></pre>
  </div>

  <script>
    let currentUser = null;
    let currentDeal = null;

    if (window.Pi) {
      window.Pi.init({ version: "2.0", sandbox: true });
    }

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

    async function lockWithTestnetFee() {
      if (!currentDeal) return;
      if (!window.Pi || !currentUser) {
        showMsg("Please click 'Sign in with Pi (Sandbox)' first.", true);
        return;
      }
      showMsg("Starting Testnet payment approval...", false);
      try {
        await window.Pi.createPayment({
          amount: 0.01,
          memo: "Pi-Trust Shield lock " + currentDeal.deal_id,
          metadata: { deal_id: currentDeal.deal_id },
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
            await setStatus("LOCKED_TERMS", "Terms locked on Testnet", paymentId);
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

    function renderDeal() {
      document.getElementById("dealBox").style.display = "block";
      document.getElementById("dealSummary").innerHTML =
        `<b>ID:</b> ${currentDeal.deal_id} | <b>Status:</b> ${currentDeal.status}`;
      document.getElementById("qrImg").src = `/api/deals/${currentDeal.deal_id}/qr.png?t=${Date.now()}`;
      document.getElementById("dealJson").innerText = JSON.stringify(currentDeal, null, 2);

      const st = currentDeal.status;
      document.getElementById("btnLock").disabled = (st !== "DRAFT");
      document.getElementById("btnDeliver").disabled = (st !== "LOCKED_TERMS");
      document.getElementById("btnComplete").disabled = (st !== "DELIVERY_SUBMITTED");
      document.getElementById("btnDispute").disabled = !(st === "LOCKED_TERMS" || st === "DELIVERY_SUBMITTED");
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
