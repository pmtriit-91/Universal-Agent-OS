const journeys = [["orient", "Orient"], ["explain", "Explain"], ["settings", "Settings"], ["recovery", "Recovery"], ["support", "Support"]];
const query = selector => document.querySelector(selector);
const tokenParams = new URLSearchParams(location.search);
const token = tokenParams.get("token") || sessionStorage.getItem("agent-os-token") || "";
if (token) sessionStorage.setItem("agent-os-token", token);
history.replaceState({}, "", location.pathname);

const state = {orientation: null, settings: null, settingsReview: null, recoveryReview: null, lastSettingsReview: null};
let reviewGeneration = 0;

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {"Authorization": `Bearer ${token}`, "Content-Type": "application/json", ...(options.headers || {})}
  });
  const data = await response.json();
  if (!response.ok) {
    const codes = Array.isArray(data.reason_codes) ? data.reason_codes.join(", ") : data.error?.code || `HTTP_${response.status}`;
    const error = new Error(codes); error.data = data; throw error;
  }
  return data;
}

function clear(target) { while (target.firstChild) target.removeChild(target.firstChild); }
function node(tag, text, className) {
  const value = document.createElement(tag);
  if (text !== undefined) value.textContent = String(text);
  if (className) value.className = className;
  return value;
}
function line(target, label, value) {
  const row = node("div", undefined, "fact");
  row.append(node("span", label, "fact-label"), node("span", value ?? "UNKNOWN", "fact-value"));
  target.append(row);
}
function card(target, title, value, cardTone = "neutral") {
  const item = node("article", undefined, "card");
  item.append(node("h3", title), node("div", value ?? "UNKNOWN", `status ${cardTone}`));
  target.append(item);
}
function tone(value) {
  if (["FRESH", "COHERENT", "CURRENT_SOURCE", "PROJECT_DECLARED", "NONE_OBSERVED", "SUPPORTED"].includes(value)) return "good";
  if (["STALE", "UNKNOWN", "COHERENCE_UNVERIFIED", "MIXED", "REVIEW_REQUIRED"].includes(value)) return "warn";
  return "bad";
}
function showNotice(message) {
  const target = query("#notice");
  target.textContent = message;
  target.classList.remove("hidden");
}
function hideNotice() { query("#notice").classList.add("hidden"); }
function showJourney(id) {
  document.querySelectorAll(".panel").forEach(item => item.classList.toggle("active", item.id === id));
  document.querySelectorAll("nav button").forEach(item => item.classList.toggle("active", item.dataset.target === id));
}
function setupNavigation() {
  const nav = query("#nav");
  journeys.forEach(([id, label], index) => {
    const button = node("button", label);
    button.type = "button";
    button.dataset.target = id;
    if (index === 0) button.className = "active";
    button.addEventListener("click", () => showJourney(id));
    nav.append(button);
  });
}
function renderSources(target, sources) {
  clear(target);
  const safe = Array.isArray(sources) ? sources.slice(0, 32) : [];
  if (!safe.length) target.append(node("li", "No verified source reference is available.", "muted"));
  safe.forEach(source => target.append(node("li", `${source.path} · ${source.availability || source.authority || "OBSERVED"} · ${(source.sha256 || "UNKNOWN").slice(0, 12)}`)));
}

async function loadOrientation() {
  invalidateReviews();
  let data;
  try { data = await api("/api/owner/orient"); }
  catch (error) { data = error.data || {}; }
  state.orientation = data;
  const cards = query("#orient-cards");
  clear(cards);
  card(cards, "Project", data.project?.project_id);
  card(cards, "Freshness", data.freshness, tone(data.freshness));
  card(cards, "Coherence", data.coherence, tone(data.coherence));
  card(cards, "Phase authority", data.phase?.state, tone(data.phase?.state));
  card(cards, "Recovery", data.recovery?.state, tone(data.recovery?.state));
  card(cards, "Process liveness", data.process_liveness, tone(data.process_liveness));
  const details = query("#orient-details"); clear(details);
  line(details, "Declared phase labels", (data.phase?.labels || []).join(" · ") || "UNKNOWN");
  line(details, "Authority", data.phase?.authority || "UNKNOWN");
  line(details, "Read authority", "Projection only; source authority and service revalidation required");
  line(details, "Next safe action", data.next_safe_action || "REESTABLISH_CONTEXT_AUTHORITY");
  line(details, "Observed interval", `${data.observed_from || "UNKNOWN"} → ${data.observed_to || "UNKNOWN"}`);
  line(details, "Limitations", (data.limitations || data.reason_codes || ["OBSERVATION_UNAVAILABLE"]).join(" · "));
  const tasks = query("#task-state"); clear(tasks);
  line(tasks, "Status basis", data.status_basis || "UNKNOWN");
  for (const task of (data.tasks || []).slice(0, 20)) line(tasks, task.id || "REDACTED", `${task.status} · ${task.owner || "UNKNOWN"}`);
  if (!(data.tasks || []).length) line(tasks, "Tasks", data.known ? "No active tasks in this bounded observation" : "UNKNOWN");
  line(tasks, "Omitted tasks", data.tasks_omitted ?? "UNKNOWN");
  renderSources(query("#orient-sources"), data.source_refs);
  query("#health").textContent = `${data.freshness || "UNKNOWN"} · ${data.coherence || "UNKNOWN"}`;
  query("#health").className = `status ${tone(data.freshness)}`;
  const canReview = data.recovery?.state === "REVIEW_REQUIRED" && Boolean(data.recovery?.plan_id);
  query("#recovery-review-button").disabled = !canReview;
  query("#recovery-review-button").textContent = canReview ? "Load exact recovery review" : `Recovery ${data.recovery?.state || "UNKNOWN"}`;
}

function renderExplanation(data) {
  const target = query("#explain-result"); clear(target); target.classList.remove("empty");
  line(target, "Topic", data.topic);
  line(target, "Project", data.project?.project_id);
  line(target, "Temporality", data.temporality);
  line(target, "Coherence", data.coherence);
  line(target, "Verdict", data.verdict);
  line(target, "Reasons", (data.reason_codes || ["UNKNOWN"]).join(", "));
  line(target, "Consequence", data.consequence);
  line(target, "Next safe action", data.next_safe_action);
  const list = node("ul", undefined, "source-list"); target.append(list); renderSources(list, data.source_refs);
}

async function loadSettings() {
  let data;
  try { data = await api("/api/owner/settings"); }
  catch (error) {
    state.settings = null; invalidateReviews();
    query("#settings-form").querySelectorAll("input,button").forEach(item => { item.disabled = true; });
    throw error;
  }
  state.settings = data;
  for (const setting of data.settings || []) {
    if (setting.field === "budgets.max_snapshot_bytes") query("#snapshot-bytes").value = setting.value;
    if (setting.field === "budgets.plan_expiry_seconds") query("#expiry-seconds").value = setting.value;
  }
  const locked = query("#locked-controls"); clear(locked);
  (data.locked_controls || []).forEach(item => locked.append(node("li", `${item.field}: ${item.value}`)));
}

function renderReview(target, review) {
  clear(target); target.classList.remove("empty");
  line(target, "Project", review.project?.project_id || review.project_id);
  line(target, "Domain", review.transaction_domain);
  line(target, "Operation", review.operation);
  line(target, "Plan", review.plan_id);
  line(target, "Plan version", review.plan_version);
  line(target, "Reviewed effect", review.effect_sha256 || review.review_sha256);
  line(target, "Expected outcome", review.expected_outcome || "Apply only the listed settings changes");
  line(target, "Consequence", review.consequence || "Policy effects are shown per field below");
  line(target, "Subject", Object.entries(review.subject || {}).map(([key, value]) => `${key}: ${value}`).join(" · ") || "Listed settings fields");
  const effects = review.effects || review.target_state || [];
  const table = node("table");
  const head = node("tr"); ["Target", "Before/current", "After/result", "Meaning"].forEach(value => head.append(node("th", value))); table.append(head);
  effects.slice(0, 20).forEach(effect => {
    const row = node("tr");
    row.append(node("td", effect.field || effect.path), node("td", effect.before ?? effect.sha256 ?? "ABSENT"),
      node("td", effect.after ?? effect.result_sha256 ?? "ABSENT"), node("td", effect.consequence || review.consequence || "EXACT_HASH_TRANSITION"));
    table.append(row);
  });
  target.append(table);
}

function renderOutcome(target, data) {
  clear(target); target.classList.remove("empty");
  line(target, "Evidence temporality", data.temporality || "CURRENT_OPERATION_RESULT");
  line(target, "Status", data.status || data.outcome || "OBSERVED");
  line(target, "Plan", data.plan_id);
  line(target, "Transaction", data.transaction_id);
  line(target, "Receipt", data.receipt_sha256 || "NOT_RETURNED");
  line(target, "Current state claimed", data.current_state_claimed === false ? "false" : "UNKNOWN");
}

async function createSettingsReview(event) {
  event.preventDefault(); hideNotice();
  invalidateReviews();
  const generation = reviewGeneration;
  const changes = {};
  const current = Object.fromEntries((state.settings?.settings || []).map(item => [item.field, item.value]));
  const snapshot = Number(query("#snapshot-bytes").value), expiry = Number(query("#expiry-seconds").value);
  if (snapshot !== current["budgets.max_snapshot_bytes"]) changes["budgets.max_snapshot_bytes"] = snapshot;
  if (expiry !== current["budgets.plan_expiry_seconds"]) changes["budgets.plan_expiry_seconds"] = expiry;
  if (!Object.keys(changes).length) { showNotice("No supported setting changed; no review was created."); return; }
  const data = await api("/api/owner/settings/review", {method: "POST", body: JSON.stringify({changes})});
  if (generation !== reviewGeneration) return;
  state.settingsReview = data.review;
  state.lastSettingsReview = data.review;
  renderReview(query("#settings-review"), data.review);
  query("#settings-confirm").checked = false; query("#settings-apply").disabled = true; query("#settings-result").disabled = false;
}

async function applySettingsReview() {
  if (!state.settingsReview || !query("#settings-confirm").checked) return;
  const review = state.settingsReview; invalidateReviews();
  const data = await api("/api/owner/settings/apply", {method: "POST", body: JSON.stringify({review, confirm: true})});
  renderOutcome(query("#settings-outcome"), data);
  query("#settings-apply").disabled = true;
  await Promise.all([loadSettings(), loadOrientation()]);
}
async function findSettingsResult() {
  const data = await api("/api/owner/settings/result", {method: "POST", body: JSON.stringify({review: state.lastSettingsReview})});
  renderOutcome(query("#settings-outcome"), data);
}

async function loadRecoveryReview() {
  invalidateReviews();
  const generation = reviewGeneration;
  const planId = state.orientation?.recovery?.plan_id;
  if (!planId) return;
  const data = await api("/api/owner/recovery/review", {method: "POST", body: JSON.stringify({plan_id: planId})});
  if (generation !== reviewGeneration) return;
  state.recoveryReview = data.review;
  renderReview(query("#recovery-review"), data.review);
  query("#recovery-confirm").checked = false; query("#recovery-apply").disabled = true;
}
async function applyRecovery() {
  if (!state.recoveryReview || !query("#recovery-confirm").checked) return;
  const review = state.recoveryReview; invalidateReviews();
  const data = await api("/api/owner/recovery/apply", {method: "POST", body: JSON.stringify({review, confirm: true})});
  renderOutcome(query("#recovery-outcome"), data);
  query("#recovery-apply").disabled = true;
  await loadOrientation();
}

async function loadSupport() {
  const data = await api("/api/owner/support");
  const target = query("#support-result"); clear(target);
  const table = node("table"), head = node("tr");
  ["Operation", "Web", "CLI", "MCP"].forEach(value => head.append(node("th", value))); table.append(head);
  Object.entries(data.operations || {}).forEach(([operation, clients]) => {
    const row = node("tr"); row.append(node("td", operation), node("td", clients.web), node("td", clients.cli), node("td", clients.mcp)); table.append(row);
  });
  target.append(table, node("p", (data.limitations || []).join(" · "), "muted"));
}

function bind() {
  setupNavigation();
  query("#refresh-orient").addEventListener("click", () => guarded(loadOrientation));
  query("#explain-form").addEventListener("submit", event => guarded(async () => { event.preventDefault(); renderExplanation(await api(`/api/owner/explain?topic=${encodeURIComponent(query("#explain-topic").value)}`)); }));
  query("#settings-form").addEventListener("submit", event => guarded(() => createSettingsReview(event)));
  query("#settings-form").addEventListener("input", invalidateReviews);
  query("#settings-confirm").addEventListener("change", event => { query("#settings-apply").disabled = !(event.target.checked && state.settingsReview); });
  query("#settings-apply").addEventListener("click", () => guarded(applySettingsReview));
  query("#settings-result").addEventListener("click", () => guarded(findSettingsResult));
  query("#recovery-review-button").addEventListener("click", () => guarded(loadRecoveryReview));
  query("#recovery-confirm").addEventListener("change", event => { query("#recovery-apply").disabled = !(event.target.checked && state.recoveryReview); });
  query("#recovery-apply").addEventListener("click", () => guarded(applyRecovery));
}
function invalidateReviews() {
  reviewGeneration += 1;
  state.settingsReview = null; state.recoveryReview = null;
  for (const kind of ["settings", "recovery"]) {
    query(`#${kind}-confirm`).checked = false;
    query(`#${kind}-apply`).disabled = true;
    const target = query(`#${kind}-review`); clear(target);
    target.append(node("p", "No current approval. Create a fresh review before applying."));
  }
}
async function guarded(operation) { try { hideNotice(); await operation(); } catch (error) { invalidateReviews(); showNotice(`Operation unavailable: ${error.message}. Review again; for uncertain settings effects, check historical result without replay.`); } }
async function start() { bind(); await guarded(async () => Promise.all([loadOrientation(), loadSettings(), loadSupport()])); }
start();
