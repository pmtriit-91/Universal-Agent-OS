// Ephemeral, read-only presentation. Source narratives keep their original language.
var missionView = null, missionFullJourney = false, missionPlanSelection = null;
var missionGuideStep = -1, missionReadGeneration = 0;

function missionCopy(vi, en) { return typeof language !== "undefined" && language === "en" ? en : vi; }
function missionElement(tag, value, className) {
  const node = document.createElement(tag);
  if (value !== undefined && value !== null) node.textContent = String(value);
  if (className) node.className = className;
  return node;
}
function missionButton(vi, en, action, className = "secondary") {
  const button = missionElement("button", missionCopy(vi, en), className);
  button.type = "button"; button.addEventListener("click", action); return button;
}
function missionMissing() { return missionCopy("Chưa có thông tin đủ rõ để trình bày.", "There is not enough clear information to show this yet."); }
function missionSection(parent, vi, en, content) {
  const section = missionElement("section", null, "mission-section");
  section.append(missionElement("h3", missionCopy(vi, en)));
  if (content instanceof Node) section.append(content);
  else section.append(missionElement("p", content || missionMissing()));
  parent.append(section); return section;
}
function missionList(values, empty) {
  if (!Array.isArray(values) || !values.length) return missionElement("p", empty || missionMissing(), "muted");
  const list = missionElement("ul", null, "mission-list");
  values.slice(0, 20).forEach(value => list.append(missionElement("li", value)));
  return list;
}
function missionStatus(value) {
  const labels = {
    completed: ["✓ Hoàn tất", "✓ Completed"], current: ["● Đang ở đây", "● You are here"],
    unopened: ["○ Chưa mở", "○ Not opened"], planned: ["○ Trong kế hoạch", "○ Planned"],
    deferred: ["◷ Tạm hoãn", "◷ Deferred"], blocked: ["! Bị chặn", "! Blocked"],
    ambiguous: ["? Thông tin chưa thống nhất", "? Conflicting information"],
    active: ["● Được ghi nhận đang làm", "● Recorded as active"],
    "in-progress": ["● Được ghi nhận đang làm", "● Recorded as active"],
    claimed: ["● Đã nhận việc", "● Assigned"], handoff: ["→ Đang bàn giao", "→ Handoff recorded"],
    waiting: ["◷ Đang chờ", "◷ Waiting"], unknown: ["? Không xác định", "? Unknown"]
  };
  return missionCopy(...(labels[value] || labels.unknown));
}
function missionParty(value) {
  const parties = {"team-lead": ["Team Lead", "Team Lead"], "team-lead-and-owner": ["Team Lead và chủ dự án", "Team Lead and Owner"], owner: ["Chủ dự án", "Owner"],
    reviewer: ["Người kiểm tra", "Reviewer"], agent: ["Trợ lý", "Agent"], external: ["Bên ngoài", "External"]};
  return parties[value] ? missionCopy(...parties[value]) : missionCopy("Chưa rõ đang chờ ai", "Who has the next turn is not established");
}
function missionOwnerAction(data) {
  if (data.owner_action === "yes") return missionCopy("Có — cần bạn quyết định.", "Yes — your decision is needed.");
  if (data.owner_action === "no") return missionCopy("Không — hiện không có quyết định nào đang chờ bạn.", "No — no decision is currently waiting for you.");
  return missionCopy("Chưa rõ — chưa có thông tin xác nhận bạn có cần quyết định hay không.", "Unknown — the available information does not establish whether a decision is needed from you.");
}
function missionQuality(data) {
  const copy = {
    updated: ["Thông tin vừa được đọc lại trong phạm vi kiểm tra.", "Information was read again within the checked scope."],
    refresh: ["Một phần thông tin cần đọc lại trước khi dựa vào trạng thái hiện tại.", "Some information needs to be refreshed before relying on its current state."],
    incomplete: ["Thông tin được đọc từ nhiều nguồn; chưa xác nhận chúng phản ánh cùng một thời điểm.", "Information comes from several sources; a shared point-in-time view has not been established."],
    unavailable: ["Chưa đọc được thông tin dự án.", "Project information could not be read."]
  };
  return missionCopy(...(copy[data.data_quality] || copy.unavailable));
}
function missionSourceNotice(parent) {
  parent.append(missionElement("p", missionCopy("Tên và mô tả dự án giữ ngôn ngữ của tài liệu gốc.", "Project names and descriptions retain the source document's language."), "muted source-language"));
}
function missionCurrentPosition(data) {
  const stage = (data.stages || []).find(item => item.id === data.position);
  if (!stage) return missionCopy("Chưa xác định được vị trí trên lộ trình.", "The current journey position is not established.");
  return `${stage.title} · ${missionStatus(stage.state)}`;
}
function renderMissionOverview(data, target) {
  const lead = missionElement("div", null, "mission-brief");
  lead.append(missionElement("p", data.project.name, "eyebrow"));
  lead.append(missionElement("h2", data.project.mission || missionCopy("Mục tiêu dự án chưa có thông tin đủ rõ.", "A clear project mission is not yet available.")));
  lead.append(missionButton("Hiểu dự án trong 1 phút", "Understand this project in 1 minute", () => { missionGuideStep = 0; renderMission(missionView); document.querySelector("#mission-guide-heading")?.focus(); }));
  target.append(lead);
  const grid = missionElement("div", null, "mission-brief-grid");
  missionSection(grid, "Bạn đang ở đâu?", "Where are we?", missionCurrentPosition(data));
  missionSection(grid, "Bây giờ", "Now", data.initiative);
  missionSection(grid, "Bạn có cần quyết định?", "Do you need to decide?", missionOwnerAction(data));
  missionSection(grid, "Tiếp theo", "Next", data.next);
  missionSection(grid, "Điều gì cần chú ý?", "What needs attention?", data.owner_action === "yes" ? missionOwnerAction(data) : missionCopy("Chưa có đánh giá tổng hợp đủ rõ về trở ngại hiện tại; xem mục giai đoạn để biết bằng chứng và giới hạn.", "A consolidated assessment of current blockers is not established; explore the stage for evidence and limitations."));
  target.append(grid);
  const continuity = missionElement("div", null, "mission-continuity");
  missionSection(continuity, "Vừa hoàn tất", "Recently completed", missionList((data.recent || []).map(item => item.title), missionCopy("Chưa có cột mốc gần đây đủ bằng chứng để hiển thị.", "No recent milestone is sufficiently evidenced for display.")));
  missionSection(continuity, "Sau đó", "Later", data.later);
  missionSection(continuity, "Giờ đang chờ ai?", "Who has the next turn?", missionParty(data.waiting_on));
  target.append(continuity);
  const quality = missionElement("aside", null, "mission-quality");
  quality.append(missionElement("strong", missionCopy("Chất lượng thông tin", "Information quality")), missionElement("p", missionQuality(data)));
  const observed = new Date(data.diagnostics?.observed_to);
  if (Number.isFinite(observed.getTime())) quality.append(missionElement("p", missionCopy("Đọc lúc ", "Read at ") + observed.toLocaleTimeString(language === "en" ? "en-GB" : "vi-VN", {hour:"2-digit",minute:"2-digit"})));
  quality.append(missionElement("p", missionCopy("Độ cập nhật của thông tin không phải kết luận dự án tốt hay xấu.", "Information freshness is not a verdict on project health.")));
  target.append(quality); missionSourceNotice(target); renderMissionGuide(data, target);
}
function renderMissionGuide(data, target) {
  if (missionGuideStep < 0) return;
  const steps = [
    ["Mục tiêu", "Mission", data.project.mission],
    ["Lộ trình", "Journey", (data.stages || []).map(item => item.title).slice(0, 4).join(" → ") + ((data.stages || []).length > 4 ? missionCopy(" · Xem thêm trong Bản đồ dự án", " · Explore more in Project Map") : "")],
    ["Vị trí hiện tại", "Current position", missionCurrentPosition(data)],
    ["Công việc hiện tại", "Current work", data.initiative],
    ["Vai trò của bạn", "Your action", missionOwnerAction(data)],
    ["Bước tiếp theo", "Next step", data.next]
  ];
  const panel = missionElement("section", null, "mission-guide"); panel.setAttribute("aria-label", missionCopy("Hiểu dự án trong 1 phút", "Understand this project in 1 minute"));
  const [vi, en, content] = steps[missionGuideStep];
  const heading = missionElement("h3", `${missionGuideStep + 1}/6 · ${missionCopy(vi, en)}`); heading.id = "mission-guide-heading"; heading.tabIndex = -1;
  panel.append(heading, missionElement("p", content || missionMissing()));
  const move = step => { missionGuideStep = step; renderMission(missionView); document.querySelector("#mission-guide-heading")?.focus(); };
  const controls = missionElement("div", null, "row");
  if (missionGuideStep) controls.append(missionButton("← Trước", "← Previous", () => move(missionGuideStep - 1)));
  if (missionGuideStep < 5) controls.append(missionButton("Tiếp →", "Next →", () => move(missionGuideStep + 1)));
  controls.append(missionButton("Đóng hướng dẫn", "Close guide", () => { missionGuideStep = -1; renderMission(missionView); target.querySelector("button")?.focus(); }));
  panel.append(controls); target.append(panel);
}
function renderMissionMap(data, target) {
  const stages = data.stages || [], anchor = stages.findIndex(item => item.id === data.position);
  const start = missionFullJourney || anchor < 0 ? 0 : Math.max(0, anchor - 2);
  const visible = missionFullJourney ? stages : stages.slice(start, start + 5);
  target.append(missionElement("p", missionCopy("Chọn một giai đoạn để xem mục tiêu, kế hoạch và bằng chứng. Bản đồ chỉ dùng để đọc.", "Choose a stage to explore its purpose, plan and evidence. This map is read-only.")));
  if (stages.length > 5) target.append(missionButton(missionFullJourney ? "Thu gọn quanh vị trí hiện tại" : "Xem toàn bộ lộ trình", missionFullJourney ? "Focus around current position" : "View full journey", () => { missionFullJourney = !missionFullJourney; renderMission(missionView); }));
  const journey = missionElement("ol", null, missionFullJourney ? "mission-journey expanded" : "mission-journey");
  visible.forEach(stage => {
    const entry = missionElement("li", null, `mission-stage ${["completed", "current", "unopened", "blocked", "deferred"].includes(stage.state) ? stage.state : "unknown"}`);
    const button = missionButton(stage.title, stage.title, () => loadMission(stage.id), "mission-stage-button");
    button.replaceChildren(missionElement("strong", stage.title), missionElement("span", missionStatus(stage.state)));
    button.setAttribute("aria-pressed", String(stage.id === data.selected));
    if (stage.id === data.position) button.setAttribute("aria-current", "step");
    entry.append(button); journey.append(entry);
  });
  target.append(journey);
  if (!stages.length) target.append(missionElement("p", missionMissing()));
  renderMissionPhase(data, target); missionSourceNotice(target);
}
function renderMissionPhase(data, target) {
  const phase = data.phase, stage = (data.stages || []).find(item => item.id === data.selected);
  if (!phase || !stage) return;
  const detail = missionElement("section", null, "mission-phase");
  const breadcrumb = missionElement("nav", null, "mission-breadcrumb"); breadcrumb.setAttribute("aria-label", missionCopy("Vị trí trong dự án", "Project location"));
  breadcrumb.append(missionElement("span", data.project.name), missionElement("span", " › "), missionElement("span", stage.title));
  detail.append(breadcrumb);
  const title = missionElement("h2", stage.title); title.id = "mission-phase-heading"; title.tabIndex = -1;
  detail.append(title, missionElement("p", missionStatus(stage.state), "mission-state"));
  missionSection(detail, "Giai đoạn này để làm gì?", "Why does this stage exist?", phase.purpose);
  missionSection(detail, "Kết quả cần đạt", "Expected outcomes", missionList(phase.outcomes));
  const plan = missionSection(detail, "Kế hoạch", "Plan", missionCopy("Hạng mục kế hoạch và công việc đã giao cho trợ lý là hai phần khác nhau.", "Planned items and tasks assigned to agents are different things."));
  const steps = missionElement("ol", null, "mission-plan");
  (phase.plan || []).forEach((item, index) => {
    const li = missionElement("li");
    const button = missionButton(item.title, item.title, () => { missionPlanSelection = index; renderMission(missionView); document.querySelector("#mission-item-heading")?.focus(); });
    button.setAttribute("aria-pressed", String(index === missionPlanSelection));
    li.append(button, missionElement("span", missionStatus(item.state), "mission-item-state")); steps.append(li);
  });
  if (!steps.children.length) plan.append(missionElement("p", missionCopy("Chưa có kế hoạch hữu hạn đủ rõ để hiển thị.", "No sufficiently clear finite plan is available.")));
  else plan.append(steps);
  const confirmed = (phase.plan || []).filter(item => item.state === "completed");
  if (confirmed.length) plan.append(missionElement("p", missionCopy(`${confirmed.length}/${phase.plan.length} hạng mục được xác nhận hoàn tất. Đây không phải phần trăm hoàn thành dự án.`, `${confirmed.length}/${phase.plan.length} items are confirmed complete. This is not a project completion percentage.`)));
  const selected = (phase.plan || [])[missionPlanSelection];
  if (selected) {
    const itemDetail = missionElement("section", null, "mission-plan-detail");
    itemDetail.append(missionElement("p", `${data.project.name} › ${stage.title} › ${selected.title}`, "mission-breadcrumb"));
    const itemTitle = missionElement("h3", selected.title); itemTitle.id = "mission-item-heading"; itemTitle.tabIndex = -1;
    itemDetail.append(itemTitle, missionElement("p", missionStatus(selected.state)));
    missionSection(itemDetail, "Mục tiêu / công việc dự kiến", "Purpose / intended work", selected.title);
    missionSection(itemDetail, "Điều kiện hoàn tất và người phụ trách", "Completion conditions and responsible party", missionCopy("Chưa có thông tin riêng đủ rõ cho hạng mục này. Trạng thái của hạng mục không chứng minh trợ lý đang chạy.", "Item-specific completion conditions and responsibility are not sufficiently established. An item's status does not prove an agent is running."));
    plan.append(itemDetail);
  }
  const rest = (phase.plan || []).filter(item => item.state !== "completed");
  missionSection(detail, "Còn lại / chưa xác nhận", "Remaining / not yet confirmed", missionList(rest.map(item => item.title), (phase.plan || []).length ? missionCopy("Các hạng mục trong kế hoạch được hiển thị đều đã được xác nhận hoàn tất.", "All items in the displayed plan are confirmed complete.") : missionMissing()));
  missionSection(detail, "Phụ thuộc", "Dependencies", missionList(phase.dependencies));
  for (const [key, vi, en] of [["blockers", "Trở ngại đang chặn", "Blockers"], ["risks", "Rủi ro", "Risks"], ["unknowns", "Điều chưa rõ", "Unknowns"], ["deferrals", "Việc tạm hoãn", "Deferred work"]]) {
    if ((phase[key] || []).length) missionSection(detail, vi, en, missionList(phase[key]));
  }
  const evidenceCopy = {local: ["✓ Đã kiểm chứng cục bộ", "✓ Locally verified"], client: ["✓ Đã kiểm tra bằng trình duyệt thực", "✓ Actual-client evidence"], "multi-environment": ["✓ Có bằng chứng nhiều môi trường", "✓ Multi-environment evidence"], field: ["✓ Có bằng chứng sử dụng thực tế", "✓ Field evidence"], released: ["✓ Đã phát hành / triển khai", "✓ Published / deployed"]};
  const evidence = (phase.evidence || []).filter(value => evidenceCopy[value]).map(value => missionCopy(...evidenceCopy[value]));
  missionSection(detail, "Bằng chứng hiện có", "Evidence available", missionList(evidence, missionCopy("Chưa có mức bằng chứng đủ rõ để khẳng định.", "An evidence level is not sufficiently established.")));
  detail.append(missionElement("p", missionCopy("Kiểm chứng cục bộ không có nghĩa đã chứng minh ngoài thực tế hoặc đã phát hành.", "Local verification does not establish field maturity or publication."), "muted"));
  missionSection(detail, "Khi nào giai đoạn hoàn tất?", "When is this stage complete?", missionList(phase.exit));
  missionSection(detail, "Bước sau giai đoạn này", "After this stage", phase.gate?.next);
  missionSection(detail, "Người giữ bước kiểm tra", "Gate responsibility", missionParty(phase.gate?.waiting_on));
  target.append(detail);
}
function renderMissionWork(data, target) {
  target.append(missionElement("p", missionCopy("Kế hoạch còn lại không đồng nghĩa đã có trợ lý nhận việc. Công việc được ghi nhận cũng chưa chứng minh trợ lý còn đang chạy.", "Remaining plans do not mean an agent has been assigned. A recorded task does not prove that its agent is currently running.")));
  const lanes = missionElement("div", null, "mission-lanes");
  const tasks = data.tasks || [], active = tasks.filter(item => ["active", "in-progress", "claimed"].includes(item.state));
  const waiting = tasks.filter(item => ["blocked", "waiting", "handoff", "review"].includes(item.state));
  const taskList = values => {
    const list = missionElement("ul", null, "mission-list");
    values.forEach(item => { const li = missionElement("li"); if (item.owner) li.append(missionElement("p", missionCopy("Phụ trách: ", "Responsible: ") + item.owner)); li.append(missionElement("strong", item.title || missionCopy("Công việc dự án", "Project work")), missionElement("p", missionStatus(item.state)), missionElement("p", missionCopy("Chưa xác minh trợ lý đang chạy ở thời điểm này.", "Agent activity is not verified live."))); list.append(li); });
    return list;
  };
  missionSection(lanes, "Đang làm", "In progress", active.length ? taskList(active) : missionCopy(data.tasks_available ? "Hiện không có công việc được ghi nhận đang thực hiện trong phạm vi này. Dự án vẫn có thể còn kế hoạch phía trước." : "Chưa đọc được danh sách công việc hiện tại.", data.tasks_available ? "No task is recorded as in progress in this scope. The project may still have planned work ahead." : "Current task information could not be read."));
  const waitingSection = missionSection(lanes, "Đang chờ", "Waiting", waiting.length ? taskList(waiting) : missionParty(data.waiting_on));
  if (data.next) waitingSection.append(missionElement("p", data.next));
  missionSection(lanes, "Tiếp theo", "Next", data.next);
  missionSection(lanes, "Vừa hoàn tất", "Recently completed", missionList((data.recent || []).map(item => item.title), missionCopy("Chưa có cột mốc gần đây đủ bằng chứng.", "No sufficiently evidenced recent milestone is available.")));
  target.append(lanes);
  const unclassified = tasks.filter(item => !["active","in-progress","claimed","blocked","waiting","handoff","review"].includes(item.state));
  if (unclassified.length) missionSection(target, "Công việc chưa xếp vào luồng hiện tại", "Work not classified in a current lane", taskList(unclassified));
  missionSourceNotice(target);
}
function renderMissionDecisions(data, target) {
  missionSection(target, "Có điều gì cần tôi quyết định không?", "Is a decision needed from me?", missionOwnerAction(data));
  if (data.decision) missionSection(target, "Điều đã được ghi nhận", "What is recorded", data.decision);
  if (data.owner_action === "yes") {
    missionSection(target, "Vì sao lúc này / tác động của quyết định", "Why now / consequences", missionCopy("Chỉ thông tin quyết định đã được ghi nhận ở trên được xác nhận. Chưa có đủ thông tin riêng về hệ quả chấp nhận hoặc chờ đợi; cần người phụ trách làm rõ trước khi quyết định.", "Only the recorded decision above is established. Specific consequences of approval or waiting are not sufficiently documented; ask the responsible party to clarify them before deciding."));
    target.append(missionElement("p", missionCopy("Trang này không cấp quyền phê duyệt mới. Các thay đổi được hỗ trợ vẫn đi qua phần Điều khiển và bước xem xét riêng.", "This page creates no new approval authority. Supported changes still use Controls and their separate review steps.")));
  }
  missionSection(target, "Giờ đang chờ ai?", "Who has the next turn?", missionParty(data.waiting_on));
  missionSection(target, "Sau đó là gì?", "What happens next?", data.next);
  missionSourceNotice(target);
}
function clearMission(loading = false) {
  missionReadGeneration++; missionView = null; missionPlanSelection = null;
  for (const id of ["mission-overview", "project-map", "mission-work", "mission-decisions"]) {
    const target = document.getElementById(id); if (target) target.replaceChildren(missionElement("p", loading ? missionCopy("Đang đọc trạng thái dự án…", "Reading project information…") : missionCopy("Chưa đọc được thông tin dự án.", "Project information is unavailable.")));
  }
}
function renderMission(data) {
  missionView = data;
  const targets = ["mission-overview", "project-map", "mission-work", "mission-decisions"].map(id => document.getElementById(id));
  targets.forEach(target => target?.replaceChildren());
  if (!data?.ok || data.availability !== "available" || !data.project) {
    targets.forEach(target => { if (target) target.append(missionElement("p", missionCopy("Chưa thể trình bày thông tin dự án đáng tin cậy. Hãy dùng Làm mới để đọc lại; đây không phải kết luận dự án thất bại.", "Reliable project information is not available. Use Refresh to read again; this is not a conclusion that the project has failed."), "mission-unavailable")); }); return;
  }
  [renderMissionOverview, renderMissionMap, renderMissionWork, renderMissionDecisions].forEach((render, index) => { if (targets[index]) render(data, targets[index]); });
}
async function loadMission(stage) {
  const generation = ++missionReadGeneration;
  try {
    const data = await api("/api/owner/project" + (stage === undefined ? "" : `?stage=${encodeURIComponent(stage)}`));
    if (generation !== missionReadGeneration) return;
    missionPlanSelection = null; renderMission(data);
    const diagnostics = document.querySelector("#mission-diagnostics"); if (diagnostics) diagnostics.replaceChildren(missionElement("pre", JSON.stringify(data.diagnostics || {}, null, 2)));
    if (stage !== undefined) document.querySelector("#mission-phase-heading")?.focus();
    return data;
  } catch (error) {
    if (generation !== missionReadGeneration || error.message === "OBSERVATION_SUPERSEDED") return;
    renderMission(null);
  }
}
function missionLanguageChanged() { if (missionView) renderMission(missionView); }
