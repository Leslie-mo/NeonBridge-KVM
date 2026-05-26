const state = {
  mode: "simulation",
  inputLocked: false,
  ws: null,
};

const $ = (id) => document.getElementById(id);

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

function pretty(data) {
  return JSON.stringify(data, null, 2);
}

function sendInput(event) {
  if (!state.ws || state.ws.readyState !== WebSocket.OPEN) return;
  state.ws.send(JSON.stringify(event));
}

function connectWs() {
  const protocol = location.protocol === "https:" ? "wss" : "ws";
  state.ws = new WebSocket(`${protocol}://${location.host}/ws/input`);
  state.ws.onmessage = () => refreshAll();
  state.ws.onclose = () => setTimeout(connectWs, 1500);
}

async function loadMode() {
  const data = await api("/api/mode");
  state.mode = data.mode;
  state.inputLocked = data.input_locked;
  $("modeLine").textContent = `${data.mode} mode - input ${data.input_locked ? "locked" : "unlocked"}${data.emergency_stopped ? " - emergency stop active" : ""}`;
  $("lockBtn").textContent = data.input_locked ? "Unlock Input" : "Lock Input";
  $("simulatorPanel").style.display = data.mode === "simulation" ? "block" : "none";
  $("simScreen").style.display = data.mode === "simulation" ? "grid" : "none";
  $("videoStream").style.display = data.mode === "simulation" ? "none" : "block";
}

async function loadSimulator() {
  if (state.mode !== "simulation") return;
  const data = await api("/api/simulator/state");
  $("screenTitle").textContent = data.title;
  $("screenBody").textContent = data.body;
  $("screenStatus").className = `status-dot ${data.status}`;
  const select = $("scenarioSelect");
  select.innerHTML = data.available_scenarios.map((name) => `<option value="${name}">${name.replaceAll("_", " ")}</option>`).join("");
  select.value = data.scenario;
  const log = await api("/api/simulator/virtual-hid-log");
  $("hidLog").textContent = pretty(log.events);
}

async function loadAi() {
  $("aiStatus").textContent = pretty(await api("/api/ai/status"));
}

function renderApproval(task) {
  const action = task.ai_output.recommended_next_action;
  return `
    <div class="approval">
      <strong>${task.status.toUpperCase()} - ${action.risk_level}</strong>
      <p>${task.ai_output.summary}</p>
      <p>${action.description}</p>
      <div class="row">
        <button data-action="approve" data-id="${task.id}">Approve</button>
        <button data-action="reject" data-id="${task.id}">Reject</button>
        <button data-action="dry-run" data-id="${task.id}">Dry Run</button>
        <button data-action="execute" data-id="${task.id}">Execute</button>
      </div>
    </div>
  `;
}

async function loadApprovals() {
  const data = await api("/api/approvals");
  $("approvals").innerHTML = data.tasks.length ? data.tasks.map(renderApproval).join("") : "<p class='muted'>No approval tasks.</p>";
}

async function loadNotifications() {
  $("notifications").textContent = pretty(await api("/api/notifications"));
}

async function loadAudit() {
  $("audit").textContent = pretty(await api("/api/audit"));
}

async function refreshAll() {
  await loadMode();
  await Promise.all([loadSimulator(), loadAi(), loadApprovals(), loadNotifications(), loadAudit()]);
}

function bindEvents() {
  $("lockBtn").addEventListener("click", () => sendInput({ command: "input_lock", locked: !state.inputLocked }));
  $("stopBtn").addEventListener("click", () => sendInput({ command: "emergency_stop" }));
  $("resetStopBtn").addEventListener("click", () => sendInput({ command: "reset_emergency_stop" }));
  $("aiEnableBtn").addEventListener("click", async () => { await api("/api/ai/enable", { method: "POST" }); refreshAll(); });
  $("aiDisableBtn").addEventListener("click", async () => { await api("/api/ai/disable", { method: "POST" }); refreshAll(); });
  $("analyzeBtn").addEventListener("click", async () => { await api("/api/ai/analyze-now", { method: "POST" }); refreshAll(); });
  $("scenarioBtn").addEventListener("click", async () => {
    await api("/api/simulator/scenario", { method: "POST", body: JSON.stringify({ scenario: $("scenarioSelect").value }) });
    refreshAll();
  });
  $("resetSimBtn").addEventListener("click", async () => { await api("/api/simulator/reset", { method: "POST" }); refreshAll(); });
  $("testNotifyBtn").addEventListener("click", async () => { await api("/api/notifications/test", { method: "POST" }); refreshAll(); });
  $("approvals").addEventListener("click", async (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) return;
    await api(`/api/approvals/${button.dataset.id}/${button.dataset.action}`, { method: "POST" });
    refreshAll();
  });
  $("simScreen").addEventListener("keydown", (event) => {
    event.preventDefault();
    sendInput({ type: "key", description: `Key ${event.key}`, payload: { key: event.key } });
  });
  $("simScreen").addEventListener("mousemove", (event) => {
    if (event.buttons) sendInput({ type: "mouse", description: "Mouse drag", payload: { dx: event.movementX, dy: event.movementY, buttons: event.buttons } });
  });
  $("simScreen").addEventListener("click", (event) => {
    $("simScreen").focus();
    sendInput({ type: "mouse", description: "Mouse click", payload: { x: event.offsetX, y: event.offsetY, buttons: 1 } });
  });
}

bindEvents();
connectWs();
refreshAll();
setInterval(refreshAll, 5000);
