PORTAL_HTML = """<!DOCTYPE html>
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
  main { max-width: 1024px; margin: 0 auto; padding: 28px 16px; }
  .hidden { display: none !important; }
  .grid { display: grid; gap: 20px; }
  @media (min-width: 768px) { .md\:grid-cols-2 { grid-template-columns: repeat(2, 1fr); } .md\:grid-cols-3 { grid-template-columns: repeat(3, 1fr); } }
  section, .bg-slate-900 { background: #0f172a; border: 1px solid #1e293b; border-radius: 16px; padding: 22px; }
  h2, h3 { margin: 6px 0 8px; color: #f8fafc; }
  p { color: #94a3b8; line-height: 1.5; }
  input { width: 100%; background: #020617; border: 1px solid #334155; color: #f8fafc; padding: 11px 14px; border-radius: 10px; font-size: 14px; margin-bottom: 10px; }
  input:focus { outline: none; border-color: #0284c7; }
  button { background: #0284c7; color: #fff; border: none; padding: 11px 18px; border-radius: 10px; font-weight: 600; cursor: pointer; font-size: 14px; }
  button:hover { opacity: 0.92; }
  .bg-emerald-600 { background: #059669; } .bg-rose-600 { background: #e11d48; } .bg-slate-800 { background: #1e293b; }
  .text-emerald-400 { color: #34d399; font-size: 12px; font-weight: 700; text-transform: uppercase; }
  .text-sky-400 { color: #38bdf8; font-size: 12px; font-weight: 700; text-transform: uppercase; }
  .text-rose-400 { color: #fb7185; } .text-amber-300 { color: #fcd34d; }
  .space-y-3 > * + * { margin-top: 12px; } .space-y-6 > * + * { margin-top: 24px; }
  code { background: #1e293b; padding: 2px 6px; border-radius: 6px; color: #38bdf8; }
</style>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen font-sans">
  <!-- Navbar -->
  <nav class="border-b border-slate-800 bg-slate-900/80 backdrop-blur sticky top-0 z-50">
    <div class="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between">
      <div class="flex items-center gap-2">
        <div class="w-8 h-8 rounded-lg bg-sky-500 flex items-center justify-center font-bold text-slate-950">L</div>
        <span class="font-bold text-lg tracking-tight">Losfon</span>
        <span class="text-xs bg-sky-500/10 text-sky-400 border border-sky-500/30 px-2 py-0.5 rounded-full">Zero-Airtime Security</span>
      </div>
      <div class="flex gap-2 text-sm">
        <button onclick="showTab('public')" id="nav-public" class="px-3 py-1.5 rounded-lg bg-sky-600 text-white font-medium">IMEI &amp; Track</button>
        <button onclick="showTab('account')" id="nav-account" class="px-3 py-1.5 rounded-lg bg-slate-800 text-slate-300 hover:bg-slate-700 font-medium">Owner Portal</button>
      </div>
    </div>
  </nav>

  <main class="max-w-5xl mx-auto px-4 py-8">
    <!-- TAB 1: PUBLIC IMEI CHECKER + EMERGENCY 6-DIGIT TRACKER -->
    <div id="tab-public" class="grid md:grid-cols-2 gap-6">
      <!-- Card A: Second-Hand Phone IMEI Checker -->
      <section class="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
        <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Second-Hand Buyer Protection</span>
        <h2 class="text-xl font-bold mt-1">Verify Phone IMEI Before Buying</h2>
        <p class="text-sm text-slate-400 mt-1">Dial <code class="text-slate-200 bg-slate-800 px-1.5 py-0.5 rounded">*#06#</code> on any phone to view its 15-digit IMEI and check if it was reported stolen.</p>

        <div class="mt-4 flex gap-2">
          <input id="imei-input" type="text" maxlength="16" placeholder="Enter 15-digit IMEI..."
            class="flex-1 bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-sky-500" />
          <button onclick="checkImei()" class="bg-emerald-600 hover:bg-emerald-500 text-white font-semibold px-5 py-2.5 rounded-xl text-sm">Check</button>
        </div>
        <div id="imei-result" class="mt-4 hidden rounded-xl p-4 border text-sm"></div>
      </section>

      <!-- Card B: Emergency 6-Digit Quick Track (No Email Needed) -->
      <section class="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
        <span class="text-xs font-semibold uppercase tracking-wider text-sky-400">Emergency Recovery Mode</span>
        <h2 class="text-xl font-bold mt-1">Locate Lost or Stolen Phone</h2>
        <p class="text-sm text-slate-400 mt-1">Enter your unique 6-digit emergency code from any browser—no email password required.</p>

        <div class="mt-4 flex gap-2">
          <input id="track-code" type="text" maxlength="6" placeholder="6-digit code (e.g. 482910)"
            class="flex-1 bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm tracking-widest font-mono focus:outline-none focus:border-sky-500" />
          <button onclick="trackDevice()" class="bg-sky-600 hover:bg-sky-500 text-white font-semibold px-5 py-2.5 rounded-xl text-sm">Locate</button>
        </div>
        <div id="track-result" class="mt-4 hidden rounded-xl p-4 border border-slate-800 bg-slate-950 text-sm space-y-2"></div>
      </section>
    </div>

    <!-- TAB 2: OWNER ACCOUNT PORTAL -->
    <div id="tab-account" class="hidden space-y-6">
      <!-- Auth Forms (Logged Out) -->
      <div id="auth-section" class="grid md:grid-cols-2 gap-6">
        <!-- Login -->
        <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6">
          <h2 class="text-lg font-bold">Owner Sign In</h2>
          <p class="text-xs text-slate-400 mt-1">Manage registered phones, view device tokens, or reset a forgotten 6-digit code.</p>
          <div class="mt-4 space-y-3">
            <input id="login-email" type="email" placeholder="Email address" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm" />
            <input id="login-pass" type="password" placeholder="Password" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm" />
            <input id="login-mfa" type="text" placeholder="MFA / Backup Code (if enabled)" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm hidden" />
            <button onclick="loginUser()" class="w-full bg-sky-600 hover:bg-sky-500 text-white font-semibold py-2.5 rounded-xl text-sm">Sign In</button>
            <p id="login-msg" class="text-xs text-rose-400"></p>
          </div>
        </div>

        <!-- Register -->
        <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6">
          <h2 class="text-lg font-bold">Create Owner Account</h2>
          <p class="text-xs text-slate-400 mt-1">Register your account once to protect multiple phones and generate backup recovery codes.</p>
          <div class="mt-4 space-y-3">
            <input id="reg-name" type="text" placeholder="Full Name" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm" />
            <input id="reg-email" type="email" placeholder="Email address" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm" />
            <input id="reg-phone" type="tel" placeholder="Emergency Alert Phone (e.g. 08113449550)" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm" />
            <input id="reg-pass" type="password" placeholder="Create Password" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm" />
            <button onclick="registerUser()" class="w-full bg-emerald-600 hover:bg-emerald-500 text-white font-semibold py-2.5 rounded-xl text-sm">Create Account</button>
            <p id="reg-msg" class="text-xs text-rose-400"></p>
          </div>
        </div>
      </div>

      <!-- Backup Codes Modal Banner -->
      <div id="backup-banner" class="hidden bg-amber-950/60 border border-amber-500/40 rounded-2xl p-5">
        <h3 class="font-bold text-amber-300 text-sm">Save Your 6 One-Time Backup Recovery Codes!</h3>
        <p class="text-xs text-amber-200/80 mt-1">Write these down or store them safely. They allow you to recover your account if your phone is lost.</p>
        <div id="backup-list" class="mt-3 grid grid-cols-3 gap-2 font-mono text-xs text-amber-100"></div>
      </div>

      <!-- Dashboard (Logged In) -->
      <div id="dashboard-section" class="hidden space-y-6">
        <div class="flex items-center justify-between bg-slate-900 border border-slate-800 rounded-2xl p-4">
          <div>
            <p class="text-xs text-slate-400">Signed in as</p>
            <p id="user-display" class="font-bold text-sm"></p>
          </div>
          <button onclick="logoutUser()" class="text-xs bg-slate-800 hover:bg-slate-700 px-3 py-1.5 rounded-lg text-slate-300">Sign Out</button>
        </div>

        <!-- Register New Phone -->
        <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6">
          <h3 class="font-bold text-base">Register a Phone</h3>
          <div class="grid md:grid-cols-3 gap-3 mt-4">
            <input id="dev-name" type="text" placeholder="Phone Model (e.g. TECNO SPARK 40)" class="bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm" />
            <input id="dev-imei" type="text" maxlength="16" placeholder="15-digit IMEI (*#06#)" class="bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm" />
            <div>
              <input id="dev-code" oninput="checkCodeAvail()" type="text" maxlength="6" placeholder="Choose Unique 6-Digit Code" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm font-mono" />
              <p id="code-avail-msg" class="text-xs mt-1 text-slate-400"></p>
            </div>
          </div>
          <button onclick="registerDevice()" class="mt-4 bg-sky-600 hover:bg-sky-500 text-white font-semibold px-5 py-2.5 rounded-xl text-sm">Register Phone &amp; Generate App Token</button>
          <p id="dev-msg" class="text-xs mt-2 text-rose-400"></p>
        </div>

        <!-- My Registered Phones -->
        <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6">
          <h3 class="font-bold text-base mb-4">My Protected Devices</h3>
          <div id="devices-list" class="space-y-3 text-sm"></div>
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
      document.getElementById("nav-public").className = tab === "public"
        ? "px-3 py-1.5 rounded-lg bg-sky-600 text-white font-medium"
        : "px-3 py-1.5 rounded-lg bg-slate-800 text-slate-300 hover:bg-slate-700 font-medium";
      document.getElementById("nav-account").className = tab === "account"
        ? "px-3 py-1.5 rounded-lg bg-sky-600 text-white font-medium"
        : "px-3 py-1.5 rounded-lg bg-slate-800 text-slate-300 hover:bg-slate-700 font-medium";
      if (tab === "account") renderAccountState();
    }

    async function checkImei() {
      const imei = document.getElementById("imei-input").value.trim();
      const box = document.getElementById("imei-result");
if (!imei) return;
box.classList.remove("hidden");
box.innerHTML = "Checking IMEI database...";
const res = await fetch(/api/imei/${encodeURIComponent(imei)});
const data = await res.json();
if (!data.registered) {
box.className = "mt-4 rounded-xl p-4 border border-slate-700 bg-slate-950 text-slate-300 text-sm";
box.innerHTML = <strong>IMEI ${data.imei}:</strong> Not registered on Losfon yet.;
} else if (data.display_status === "STOLEN") {
box.className = "mt-4 rounded-xl p-4 border border-rose-500/50 bg-rose-950/50 text-rose-200 text-sm";
box.innerHTML = <div class="font-bold text-rose-400 text-base">⚠ STATUS: STOLEN</div><p class="mt-1">${data.device_name} (${data.imei}) — ${data.warning}</p>;
} else {
box.className = "mt-4 rounded-xl p-4 border border-emerald-500/50 bg-emerald-950/40 text-emerald-200 text-sm";
box.innerHTML = <div class="font-bold text-emerald-400 text-base">✓ STATUS: SAFE</div><p class="mt-1">${data.device_name} (${data.imei}) is verified clean.</p>;
}
}
async function trackDevice() {
const code = document.getElementById("track-code").value.trim();
const box = document.getElementById("track-result");
if (code.length !== 6) return;
box.classList.remove("hidden");
box.innerHTML = "Locating device...";
const res = await fetch(/api/track/${encodeURIComponent(code)});
const data = await res.json();
if (!res.ok) {
box.innerHTML = <p class="text-rose-400">${data.detail || "Invalid code"}</p>;
return;
}
const badge = data.status === "STOLEN"
? <span class="px-2 py-0.5 rounded bg-rose-600 text-white text-xs font-bold">STOLEN</span>
: <span class="px-2 py-0.5 rounded bg-emerald-600 text-white text-xs font-bold">SAFE</span>;
const simAlert = data.sim_swapped
? <p class="text-amber-400 font-semibold">⚠ SIM SWAP DETECTED: ${data.current_sim}</p>
: "";
const mapBtn = data.maps_url
? <a href="${data.maps_url}" target="_blank" class="inline-block mt-2 bg-sky-600 hover:bg-sky-500 text-white font-semibold px-4 py-2 rounded-lg text-xs">Open Live Location in Google Maps ↗</a>
: <p class="text-slate-400 text-xs">Waiting for first GPS ping from Android app...</p>;
box.innerHTML = `

${data.device_name}
${badge}
IMEI: ${{data.imei} • Battery: ${{data.battery_level ?? "?"}% • Network: ${data.network_type ?? "N/A"}
${simAlert}

${mapBtn}
${data.status !== "STOLEN" ? <button onclick="markStolen('${code}')" class="mt-2 bg-rose-600 hover:bg-rose-500 text-white font-semibold px-4 py-2 rounded-lg text-xs">Mark as Stolen</button> : ""}
`;
}
async function markStolen(code) {
if (!confirm("Flag this phone as STOLEN on the public IMEI registry?")) return;
await fetch(/api/track/${encodeURIComponent(code)}/stolen, { method: "POST" });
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
document.getElementById("backup-list").innerHTML = data.backup_recovery_codes.map(c => <div class="bg-slate-950 p-2 rounded border border-amber-500/30 text-center">${c}</div>).join("");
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
const res = await fetch(/api/codes/check/${encodeURIComponent(code)});
const data = await res.json();
if (!res.ok) {
el.className = "text-xs mt-1 text-rose-400";
el.textContent = data.detail;
} else if (data.available) {
el.className = "text-xs mt-1 text-emerald-400";
el.textContent = "✓ Available!";
} else {
el.className = "text-xs mt-1 text-rose-400";
el.textContent = "✗ Already taken, choose another.";
}
}
async function registerDevice() {
const msg = document.getElementById("dev-msg");
msg.textContent = "";
const res = await fetch("/api/devices/register", {
method: "POST",
headers: { "Content-Type": "application/json", "Authorization": Bearer ${authToken} },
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
loadMyDevices();
}
async function loadMyDevices() {
const list = document.getElementById("devices-list");
const res = await fetch("/api/devices/mine", { headers: { "Authorization": Bearer ${authToken} } });
if (!res.ok) { logoutUser(); return; }
const devices = await res.json();
if (!devices.length) {
list.innerHTML = <p class="text-slate-400">No phones registered yet. Add your phone above to generate its Android App Token.</p>;
return;
}
list.innerHTML = devices.map(d => `


${d.device_name} (${d.imei})
${d.status}
6-Digit Emergency Code: ${d.emergency_code}
Android App Token: ${d.device_token}
${d.status === 'STOLEN' ? <button onclick="recoverDevice(${d.id})" class="mt-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold px-3 py-1.5 rounded-lg">Mark Recovered (SAFE)</button> : ""}

`).join("");
}
async function recoverDevice(id) {
await fetch(/api/devices/${id}/recover, { method: "POST", headers: { "Authorization": Bearer ${authToken} } });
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



"""


