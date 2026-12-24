from fastapi.responses import HTMLResponse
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
    <input id="seller" value="@mook78mook" />
    <input id="buyer" value="@buyer_demo" />
    <input id="title" value="Used Phone - Local P2P Check" />
    <input id="amount" type="number" step="0.01" value="2.5" />
    <textarea id="terms" rows="2">Inspect screen and battery in person; confirm receipt via QR.</textarea>
    <button onclick="createDeal()">Create Deal & Generate SHA-256</button>
  </div>

  <div class="card" id="dealBox" style="display:none;">
    <h3>2. Deal Status & Receipt</h3>
    <div id="dealSummary"></div>
    <img id="qrImg" class="qr" alt="Receipt QR" />
    <button onclick="lockWithTestnetFee()">Lock Terms + Testnet Fee (Pi SDK)</button>
    <button class="secondary" onclick="setStatus('DELIVERY_SUBMITTED', 'Seller marked delivered')">Mark Delivery Submitted</button>
    <button class="secondary" onclick="setStatus('COMPLETED', 'Buyer confirmed receipt')">Confirm Completed</button>
    <button class="secondary" onclick="setStatus('DISPUTE', 'Dispute opened for review')">Open Dispute</button>
    <pre><code id="dealJson"></code></pre>
  </div>

  <script>
    let currentUser = null;
    let currentDeal = null;

    if (window.Pi) {
      window.Pi.init({ version: "2.0", sandbox: true });
    }

    async function signInWithPi() {
      if (!window.Pi) {
        document.getElementById("userStatus").innerText = "Open inside Pi Browser Sandbox for Pi Auth.";
        return;
      }
      const auth = await window.Pi.authenticate(["username", "payments"], () => {});
      currentUser = auth.user;
      document.getElementById("userStatus").innerText = "Signed in as @" + currentUser.username;
    }

    async function createDeal() {
      const body = {
        seller_pi_user: document.getElementById("seller").value,
        buyer_pi_user: document.getElementById("buyer").value,
        item_title: document.getElementById("title").value,
        amount_pi_testnet: parseFloat(document.getElementById("amount").value || "0"),
        delivery_terms: document.getElementById("terms").value,
      };
      const res = await fetch("/api/deals", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      currentDeal = await res.json();
      renderDeal();
    }

    async function lockWithTestnetFee() {
      if (!currentDeal) return;
      let paymentId = null;
      if (window.Pi && currentUser) {
        await window.Pi.createPayment({
          amount: 0.01,
          memo: "Pi-Trust Shield lock " + currentDeal.deal_id,
          metadata: { deal_id: currentDeal.deal_id },
        }, {
          onReadyForServerApproval: () => {},
          onReadyForServerCompletion: (txid) => { paymentId = txid; },
          onCancel: () => {},
          onError: () => {},
        });
      }
      await setStatus("LOCKED_TERMS", "Terms locked on Testnet", paymentId);
    }

    async function setStatus(nextStatus, note, paymentId = null) {
      if (!currentDeal) return;
      const res = await fetch(`/api/deals/${currentDeal.deal_id}/transition`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ next_status: nextStatus, note, pi_payment_id: paymentId }),
      });
      currentDeal = await res.json();
      renderDeal();
    }

    function renderDeal() {
      document.getElementById("dealBox").style.display = "block";
      document.getElementById("dealSummary").innerHTML =
        `<b>ID:</b> ${currentDeal.deal_id} | <b>Status:</b> ${currentDeal.status}`;
      document.getElementById("qrImg").src = `/api/deals/${currentDeal.deal_id}/qr.png?t=${Date.now()}`;
      document.getElementById("dealJson").innerText = JSON.stringify(currentDeal, null, 2);
    }
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE

from fastapi.responses import PlainTextResponse

@app.get("/validation-key.txt", response_class=PlainTextResponse)
def validation_key():
    return "da2fa51f092589c2e66f6931ab30a21ae1337f9b05b6dbfa353559c4f43d2086e41ff6654c1a27ffbb1e35a2330cd03b8a83af7daee1e0c6cc75c62f04d0c3bd"
