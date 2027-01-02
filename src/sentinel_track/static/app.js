let authToken = localStorage.getItem("losfon_token") || "";
let userEmail = localStorage.getItem("losfon_email") || "";
let latestBackupCodes = [];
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
box.innerHTML = "IMEI " + data.imei + ": Not registered on Losfon yet.";
} else if (data.display_status === "STOLEN") {
box.className = "result-box res-stolen";
box.innerHTML = "⚠ STATUS: STOLEN" + data.device_name + " (" + data.imei + ") — " + data.warning;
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
box.innerHTML = "";
const header = document.createElement("div");
const title = document.createElement("strong");
title.textContent = data.device_name;
const badge = document.createElement("span");
badge.className = data.status === "STOLEN" ? "badge badge-stolen" : "badge badge-safe";
badge.textContent = data.status;
header.append(title, badge);
const meta = document.createElement("p");
meta.style.marginTop = "6px";
meta.textContent = "IMEI: " + data.imei + " • Battery: " + (data.battery_level !== null ? data.battery_level : "?") + "%";
box.append(header, meta);
if (data.sim_swapped) {
const simWarn = document.createElement("p");
simWarn.style.color = "#fbbf24";
simWarn.textContent = "SIM SWAP DETECTED: " + data.current_sim;
box.append(simWarn);
}
if (data.maps_url) {
const mapLink = document.createElement("a");
mapLink.href = data.maps_url;
mapLink.target = "_blank";
mapLink.style.cssText = "display:inline-block;margin-right:8px;background:#0284c7;color:#fff;padding:8px 14px;border-radius:8px;text-decoration:none;font-size:12px;font-weight:600;";
mapLink.textContent = "Open Live Location in Maps";
box.append(mapLink);
} else {
const waitMsg = document.createElement("p");
waitMsg.textContent = "Waiting for first GPS ping from Android app...";
box.append(waitMsg);
}
if (data.status !== "STOLEN") {
const stolenBtn = document.createElement("button");
stolenBtn.className = "btn-red";
stolenBtn.style.cssText = "padding:8px 14px;font-size:12px;";
stolenBtn.textContent = "Mark as Stolen";
stolenBtn.onclick = async () => {
if (!confirm("Flag this phone as STOLEN on the public IMEI registry?")) return;
await fetch("/api/track/" + encodeURIComponent(code) + "/stolen", { method: "POST" });
trackDevice();
};
box.append(stolenBtn);
}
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
latestBackupCodes = data.backup_recovery_codes || [];
document.getElementById("backup-banner").classList.remove("hidden");
const list = document.getElementById("backup-list");
list.innerHTML = "";
latestBackupCodes.forEach(c => {
const item = document.createElement("div");
item.className = "backup-item";
item.textContent = c;
list.append(item);
});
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
userEmail = "";
latestBackupCodes = [];
localStorage.removeItem("losfon_token");
localStorage.removeItem("losfon_email");
["login-email", "login-pass", "login-mfa", "reg-name", "reg-email", "reg-phone", "reg-pass"].forEach(id => {
const el = document.getElementById(id);
if (el) el.value = "";
});
document.getElementById("login-msg").textContent = "";
document.getElementById("reg-msg").textContent = "";
document.getElementById("backup-banner").classList.add("hidden");
document.getElementById("devices-list").innerHTML = "";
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
list.innerHTML = "";
if (!devices.length) {
list.textContent = "No phones registered yet. Add your phone above to generate its Android App Token.";
return;
}
devices.forEach(d => {
const card = document.createElement("div");
card.className = "dev-item";
const top = document.createElement("div");
const nameEl = document.createElement("strong");
nameEl.textContent = d.device_name + " (" + d.imei + ")";
const badge = document.createElement("span");
badge.className = d.status === "STOLEN" ? "badge badge-stolen" : "badge badge-safe";
badge.textContent = d.status;
top.append(nameEl, badge);
const codeRow = document.createElement("div");
codeRow.innerHTML = "Unique 6-Digit Code: " + d.emergency_code + "";
const tokRow = document.createElement("div");
tokRow.innerHTML = "Android App Token: " + d.device_token + "";
card.append(top, codeRow, tokRow);
if (d.status === "STOLEN") {
const recBtn = document.createElement("button");
recBtn.className = "btn-green";
recBtn.style.cssText = "margin-top:8px;padding:6px 12px;font-size:12px;";
recBtn.textContent = "Mark Recovered (SAFE)";
recBtn.onclick = async () => {
await fetch("/api/devices/" + d.id + "/recover", { method: "POST", headers: { "Authorization": "Bearer " + authToken } });
loadMyDevices();
};
card.append(recBtn);
}
list.append(card);
});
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
document.querySelectorAll(".pw-eye").forEach(btn => {
btn.addEventListener("click", () => {
const input = document.getElementById(btn.getAttribute("data-target"));
if (!input) return;
const isHidden = input.type === "password";
input.type = isHidden ? "text" : "password";
btn.style.color = isHidden ? "#38bdf8" : "#94a3b8";
});
});
document.getElementById("btn-copy-backups").addEventListener("click", async () => {
if (!latestBackupCodes.length) return;
const text = "Losfon One-Time Backup Recovery Codes:\n" + latestBackupCodes.join("\n");
await navigator.clipboard.writeText(text);
const btn = document.getElementById("btn-copy-backups");
btn.textContent = "Copied!";
setTimeout(() => { btn.textContent = "Copy All Codes"; }, 2000);
});
document.getElementById("nav-public").addEventListener("click", () => showTab("public"));
document.getElementById("nav-account").addEventListener("click", () => showTab("account"));
document.getElementById("btn-check-imei").addEventListener("click", checkImei);
document.getElementById("btn-locate").addEventListener("click", trackDevice);
document.getElementById("btn-login").addEventListener("click", loginUser);
document.getElementById("btn-register").addEventListener("click", registerUser);
document.getElementById("btn-logout").addEventListener("click", logoutUser);
document.getElementById("dev-code").addEventListener("input", checkCodeAvail);
document.getElementById("btn-add-device").addEventListener("click", registerDevice);
