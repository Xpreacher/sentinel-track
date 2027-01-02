PORTAL_HTML = """rn<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Losfon — Anti-Theft Recovery &amp; IMEI Verification</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: #020617; color: #f1f5f9; }
    nav { background: #0f172a; border-bottom: 1px solid #1e293b; padding: 14px 20px; position: sticky; top: 0; z-index: 50; }
    nav > div { max-width: 1024px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
    .brand { display: flex; align-items: center; gap: 10px; }
    .logo-badge { width: 32px; height: 32px; border-radius: 8px; background: #0284c7; display: flex; align-items: center; justify-content: center; font-weight: 800; color: #fff; }
    .pill { font-size: 11px; background: rgba(14,165,233,0.12); color: #38bdf8; border: 1px solid rgba(14,165,233,0.3); padding: 2px 8px; border-radius: 999px; font-weight: 600; }
    main { max-width: 1024px; margin: 0 auto; padding: 28px 16px; }
    .hidden { display: none !important; }
    .grid { display: grid; gap: 20px; }
    @media (min-width: 768px) { .grid-2 { grid-template-columns: repeat(2, 1fr); } .grid-3 { grid-template-columns: repeat(3, 1fr); } }
    .card { background: #0f172a; border: 1px solid #1e293b; border-radius: 16px; padding: 22px; }
    h2, h3 { margin: 6px 0 8px; color: #f8fafc; }
    p { color: #94a3b8; line-height: 1.5; margin: 0 0 12px; font-size: 14px; }
    input { width: 100%; background: #020617; border: 1px solid #334155; color: #f8fafc; padding: 11px 14px; border-radius: 10px; font-size: 14px; margin-bottom: 10px; }
    input:focus { outline: none; border-color: #0284c7; }
    button { background: #0284c7; color: #fff; border: none; padding: 10px 18px; border-radius: 10px; font-weight: 600; cursor: pointer; font-size: 14px; }
    button:hover { opacity: 0.92; }
    .btn-green { background: #059669; } .btn-red { background: #e11d48; } .btn-dark { background: #1e293b; color: #cbd5e1; }
    .tag-green { color: #34d399; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; }
    .tag-blue { color: #38bdf8; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; }
    .result-box { margin-top: 14px; padding: 14px; border-radius: 12px; border: 1px solid #334155; background: #020617; font-size: 14px; line-height: 1.6; }
    .res-safe { border-color: rgba(16,185,129,0.5); background: rgba(6,78,59,0.3); color: #a7f3d0; }
    .res-stolen { border-color: rgba(244,63,94,0.5); background: rgba(136,19,55,0.35); color: #fecdd3; }
    .backup-box { background: rgba(120,53,15,0.35); border: 1px solid rgba(245,158,11,0.45); border-radius: 16px; padding: 18px; margin-bottom: 20px; }
    .backup-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 10px; font-family: monospace; }
    .backup-item { background: #020617; border: 1px solid rgba(245,158,11,0.3); padding: 8px; border-radius: 8px; text-align: center; color: #fde68a; }
    .dev-item { background: #020617; border: 1px solid #334155; border-radius: 12px; padding: 14px; margin-bottom: 12px; line-height: 1.7; }
    .badge { padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; color: #fff; margin-left: 8px; }
    .badge-safe { background: #059669; } .badge-stolen { background: #e11d48; }
    code { background: #1e293b; padding: 2px 6px; border-radius: 6px; color: #38bdf8; font-family: monospace; }
    .err { color: #fb7185; font-size: 13px; margin-top: 6px; }
  </style>
</head>
<body>
  <nav>
    <div>
      <div class="brand">
        <div class="logo-badge">L</div>
        <strong style="font-size:18px;">Losfon</strong>
        <span class="pill">ZERO-AIRTIME SECURITY</span>
      </div>
      <div style="display:flex; gap:8px;">
        <button id="nav-public" onclick="showTab('public')">IMEI &amp; Track</button>
        <button id="nav-account" class="btn-dark" onclick="showTab('account')">Owner Portal</button>
      </div>
    </div>
  </nav>

  <main>
    <div id="tab-public" class="grid grid-2">
      <section class="card">
        <span class="tag-green">Second-Hand Buyer Protection</span>
        <h2>Verify Phone IMEI Before Buying</h2>
        <p>Dial <code>*#06#</code> on any phone to view its 15-digit IMEI and check if it was reported stolen.</p>
        <input id="imei-input" type="text" maxlength="16" placeholder="Enter 15-digit IMEI..." />
        <button class="btn-green" onclick="checkImei()">Check</button>
        <div id="imei-result" class="result-box hidden"></div>
      </section>

      <section class="card">
        <span class="tag-blue">Emergency Recovery Mode</span>
        <h2>Locate Lost or Stolen Phone</h2>
        <p>Enter your unique 6-digit emergency code from any browser—no email password required.</p>
        <input id="track-code" type="text" maxlength="6" placeholder="6-digit code (e.g. 482910)" style="font-family:monospace; letter-spacing:2px;" />
        <button onclick="trackDevice()">Locate</button>
        <div id="track-result" class="result-box hidden"></div>
      </section>
    </div>

    <div id="tab-account" class="hidden">
      <div id="auth-section" class="grid grid-2">
        <div class="card">
          <h3>Owner Sign In</h3>
          <p>Manage registered phones, copy app tokens, or reset a forgotten 6-digit code.</p>
          <input id="login-email" type="email" placeholder="Email address" />
          <input id="login-pass" type="password" placeholder="Password" />
          <input id="login-mfa" type="text" placeholder="MFA / Backup Code (if enabled)" class="hidden" />
          <button style="width:100%;" onclick="loginUser()">Sign In</button>
          <div id="login-msg" class="err"></div>
        </div>

        <div class="card">
          <h3>Create Owner Account</h3>
          <p>Register your account once to protect multiple phones and get one-time backup codes.</p>
          <input id="reg-name" type="text" placeholder="Full Name" />
          <input id="reg-email" type="email" placeholder="Email address" />
          <input id="reg-phone" type="tel" placeholder="Emergency Alert Phone (e.g. 08113449550)" />
          <input id="reg-pass" type="password" placeholder="Create Password" />
          <button class="btn-green" style="width:100%;" onclick="registerUser()">Create Account</button>
          <div id="reg-msg" class="err"></div>
        </div>
      </div>

      <div id="backup-banner" class="backup-box hidden">
        <strong style="color:#fcd34d;">Save Your 6 One-Time Backup Recovery Codes!</strong>
        <p style="color:#fde68a; margin-top:4px;">Write these down safely. They allow you to recover your account if your phone is stolen.</p>
        <div id="backup-list" class="backup-grid"></div>
      </div>

      <div id="dashboard-section" class="hidden">
        <div class="card" style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
          <div>
            <span style="font-size:12px; color:#94a3b8;">Signed in as</span><br/>
            <strong id="user-display"></strong>
          </div>
          <button class="btn-dark" onclick="logoutUser()">Sign Out</button>
        </div>

        <div class="card" style="margin-bottom:20px;">
          <h3>Register a Phone</h3>
          <div class="grid grid-3" style="margin-top:12px;">
            <input id="dev-name" type="text" placeholder="Phone Model (e.g. TECNO SPARK 40)" />
            <input id="dev-imei" type="text" maxlength="16" placeholder="15-digit IMEI (*#06#)" />
            <div>
              <input id="dev-code" oninput="checkCodeAvail()" type="text" maxlength="6" placeholder="Choose Unique 6-Digit Code" style="font-family:monospace;" />
              <div id="code-avail-msg" style="font-size:12px; margin-bottom:8px;"></div>
            </div>
          </div>
          <button onclick="registerDevice()">Register Phone &amp; Generate App Token</button>
          <div id="dev-msg" class="err"></div>
        </div>

        <div class="card">
          <h3>My Protected Devices</h3>
          <div id="devices-list" style="margin-top:12px;"></div>
        </div>
      </div>
    </div>
  </main>

  <script>
    let authToken = localStorage.getItem("losfon_token") || "";
    let userEmail = localStorage.getItem("losfon_email") || "";

    function showTab(tab) {
      document.getElementById("tab-public").classList.toggle("hidden", tab !== "public");
      document.getElementById("tab-account").classList.toggle("hidden", tab !== "account");
      document.getElementById("nav-public").className = tab === "public" ? "" : "btn-dark";
      document.getElementById("nav-account").className = tab === "account" ? "" : "btn-dark";
      if (tab === "account") renderAccountState();
    }

    async function checkImei() {
      const imei = document.getElementById("imei-input").value.trim();
      const box = document.getElementById("imei-result");
      if (!imei) return;
      box.className = "result-box";
      box.textContent = "Checking IMEI database...";
      const res = await fetch("/api/imei/" + encodeURIComponent(imei));
      const data = await res.json();
      if (!data.registered) {
        box.innerHTML = "<strong>IMEI " + data.imei + ":</strong> Not registered on Losfon yet.";
      } else if (data.display_status === "STOLEN") {
        box.className = "result-box res-stolen";
        box.innerHTML = "<strong>&#9888; STATUS: STOLEN</strong><br/>" + data.device_name + " (" + data.imei + ") — " + data.warning;
      } else {
        box.className = "result-box res-safe";
box.innerHTML = "✓ STATUS: SAFE" + data.device_name + " (" + data.imei + ") is verified clean.";
}
}
async function trackDevice() {
const code = document.getElementById("track-code").value.trim();
const box = document.getElementById("track-result");
if (code.length !== 6) {
box.className = "result-box";
box.textContent = "Please enter a valid 6-digit emergency code.";
return;
}
box.className = "result-box";
box.textContent = "Locating device...";
const res = await fetch("/api/track/" + encodeURIComponent(code));
const data = await res.json();
if (!res.ok) {
box.innerHTML = "" + (data.detail || "Invalid code") + "";
return;
}
const badge = data.status === "STOLEN"
? "STOLEN"
: "SAFE";
const simAlert = data.sim_swapped
? "⚠ SIM SWAP DETECTED: " + data.current_sim + ""
: "";
const mapBtn = data.maps_url
? "Open Live Location in Maps ↗ "
: "Waiting for first GPS ping from Android app...";
const stolenBtn = data.status !== "STOLEN"
? "<button class='btn-red' style='margin-top:10px;padding:8px 14px;font-size:12px;' onclick="markStolen('" + code + "')">Mark as Stolen"
: "";
box.innerHTML = "" + data.device_name + "" + badge +
"IMEI: " + data.imei + " • Battery: " + (data.battery_level !== null ? data.battery_level : "?") + "%" +
simAlert + mapBtn + stolenBtn;
}
async function markStolen(code) {
if (!confirm("Flag this phone as STOLEN on the public IMEI registry?")) return;
await fetch("/api/track/" + encodeURIComponent(code) + "/stolen", { method: "POST" });
trackDevice();
}
async function registerUser() {
const msg = document.getElementById("reg-msg");
msg.textContent = "";
const res = await fetch("/api/auth/register", {
method: "POST",
headers: { "Content-Type": "application/json" },
body: JSON.stringify({
full_name: document.getElementById("reg-name").value,
email: document.getElementById("reg-email").value,
emergency_contact: document.getElementById("reg-phone").value,
password: document.getElementById("reg-pass").value
})
});
const data = await res.json();
if (!res.ok) { msg.textContent = data.detail || "Registration failed"; return; }
authToken = data.access_token;
userEmail = data.user.email;
localStorage.setItem("losfon_token", authToken);
localStorage.setItem("losfon_email", userEmail);
document.getElementById("backup-banner").classList.remove("hidden");
document.getElementById("backup-list").innerHTML = data.backup_recovery_codes.map(function(c) {
return "" + c + "";
}).join("");
renderAccountState();
}
async function loginUser() {
const msg = document.getElementById("login-msg");
msg.textContent = "";
const res = await fetch("/api/auth/login", {
method: "POST",
headers: { "Content-Type": "application/json" },
body: JSON.stringify({
email: document.getElementById("login-email").value,
password: document.getElementById("login-pass").value,
mfa_code: document.getElementById("login-mfa").value || null
})
});
const data = await res.json();
if (!res.ok) {
if (data.detail === "MFA_REQUIRED") {
document.getElementById("login-mfa").classList.remove("hidden");
msg.textContent = "Enter your MFA or Backup Recovery Code.";
} else {
msg.textContent = data.detail || "Login failed";
}
return;
}
authToken = data.access_token;
userEmail = data.user.email;
localStorage.setItem("losfon_token", authToken);
localStorage.setItem("losfon_email", userEmail);
renderAccountState();
}
function logoutUser() {
authToken = "";
localStorage.removeItem("losfon_token");
localStorage.removeItem("losfon_email");
renderAccountState();
}
async function checkCodeAvail() {
const code = document.getElementById("dev-code").value.trim();
const el = document.getElementById("code-avail-msg");
if (code.length < 6) { el.textContent = ""; return; }
const res = await fetch("/api/codes/check/" + encodeURIComponent(code));
const data = await res.json();
if (!res.ok) {
el.style.color = "#fb7185";
el.textContent = data.detail;
} else if (data.available) {
el.style.color = "#34d399";
el.textContent = "Available!";
} else {
el.style.color = "#fb7185";
el.textContent = "Already taken, choose another.";
}
}
async function registerDevice() {
const msg = document.getElementById("dev-msg");
msg.textContent = "";
const res = await fetch("/api/devices/register", {
method: "POST",
headers: { "Content-Type": "application/json", "Authorization": "Bearer " + authToken },
body: JSON.stringify({
device_name: document.getElementById("dev-name").value,
imei: document.getElementById("dev-imei").value,
emergency_code: document.getElementById("dev-code").value
})
});
const data = await res.json();
if (!res.ok) { msg.textContent = data.detail || "Error registering device"; return; }
document.getElementById("dev-name").value = "";
document.getElementById("dev-imei").value = "";
document.getElementById("dev-code").value = "";
document.getElementById("code-avail-msg").textContent = "";
loadMyDevices();
}
async function loadMyDevices() {
const list = document.getElementById("devices-list");
const res = await fetch("/api/devices/mine", { headers: { "Authorization": "Bearer " + authToken } });
if (!res.ok) { logoutUser(); return; }
const devices = await res.json();
if (!devices.length) {
list.innerHTML = "No phones registered yet. Add your phone above to generate its Android App Token.";
return;
}
list.innerHTML = devices.map(function(d) {
const badgeClass = d.status === "STOLEN" ? "badge badge-stolen" : "badge badge-safe";
const recoverBtn = d.status === "STOLEN"
? "Mark Recovered (SAFE)"
: "";
return "" +
"" + d.device_name + " (" + d.imei + ")" + d.status + "" +
"Unique 6-Digit Code: " + d.emergency_code + "" +
"Android App Token: " + d.device_token + "" +
recoverBtn +
"";
}).join("");
}
async function recoverDevice(id) {
await fetch("/api/devices/" + id + "/recover", { method: "POST", headers: { "Authorization": "Bearer " + authToken } });
loadMyDevices();
}
function renderAccountState() {
const loggedIn = Boolean(authToken);
document.getElementById("auth-section").classList.toggle("hidden", loggedIn);
document.getElementById("dashboard-section").classList.toggle("hidden", !loggedIn);
if (loggedIn) {
document.getElementById("user-display").textContent = userEmail;
loadMyDevices();
}
}


rn"""
