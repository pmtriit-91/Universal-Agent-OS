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
function missionOwnerParticipation(data) {
  const isOwnerTurn = data.waiting_on === "owner" || data.waiting_on === "team-lead-and-owner";
  if (isOwnerTurn) {
    return missionCopy(
      "Bước hiện tại đang chờ bạn cùng tham gia xem xét và đánh giá sản phẩm.",
      "The current step is waiting for your product review and feedback."
    );
  }
  return missionCopy(
    "Không yêu cầu bạn xem xét ở bước này; các bên phụ trách đang tiếp tục công việc.",
    "No review is needed from you at this step; work continues with responsible parties."
  );
}
function missionWhoHasTheBall(data) {
  const party = missionParty(data.waiting_on);
  const nextWork = data.next || data.initiative;
  if (nextWork) {
    return `${party} · ${missionCopy("Cần hoàn tất trước khi tiếp tục:", "Required:")} ${nextWork}`;
  }
  return party;
}
function missionAttention(data) {
  if (data.owner_action === "yes") {
    return missionOwnerAction(data);
  }
  const hasBlockers = Array.isArray(data.phase?.blockers) && data.phase.blockers.length > 0;
  if (hasBlockers) {
    return missionCopy("Có trở ngại trong giai đoạn này; xem mục Bản đồ dự án để biết chi tiết.", "There are blockers in this stage; explore Project Map for details.");
  }
  return missionCopy(
    "Không có trở ngại nào đang chặn; công việc và kiểm định đang tiến hành theo kế hoạch.",
    "No immediate blocker is recorded; work and verification are proceeding as planned."
  );
}
function renderJourneyStrip(data) {
  const strip = missionElement("div", null, "mission-journey-strip");
  
  // 1. Vừa hoàn tất
  const recentItem = (data.recent && data.recent[0]) ? data.recent[0].title : null;
  const step1 = missionElement("div", null, "journey-step step-done");
  step1.append(
    missionElement("span", missionCopy("01 · VỪA HOÀN TẤT", "01 · JUST COMPLETED"), "journey-tag"),
    missionElement("strong", recentItem || missionCopy("Chặng trước đã hoàn tất", "Previous stage closed")),
    missionElement("span", "✓", "journey-icon")
  );
  
  const conn1 = missionElement("div", "→", "journey-arrow");

  // 2. Bạn đang ở đây
  const stage = (data.stages || []).find(item => item.id === data.position);
  const step2 = missionElement("div", null, "journey-step step-current");
  step2.append(
    missionElement("span", missionCopy("02 · BẠN ĐANG Ở ĐÂY", "02 · YOU ARE HERE"), "journey-tag active"),
    missionElement("strong", stage ? stage.title : missionCurrentPosition(data)),
    missionElement("span", data.initiative ? data.initiative : missionStatus(stage ? stage.state : "current"), "journey-sub")
  );

  const conn2 = missionElement("div", "→", "journey-arrow");

  // 3. Tiếp theo
  const step3 = missionElement("div", null, "journey-step step-next");
  step3.append(
    missionElement("span", missionCopy("03 · TIẾP THEO", "03 · NEXT"), "journey-tag"),
    missionElement("strong", data.next || missionCopy("Kiểm định sản phẩm", "Product verification")),
    missionElement("span", "→", "journey-icon")
  );

  if (data.later) {
    const conn3 = missionElement("div", "→", "journey-arrow");
    const step4 = missionElement("div", null, "journey-step step-later");
    step4.append(
      missionElement("span", missionCopy("04 · SAU ĐÓ", "04 · LATER"), "journey-tag"),
      missionElement("strong", data.later),
      missionElement("span", "◷", "journey-icon")
    );
    strip.append(step1, conn1, step2, conn2, step3, conn3, step4);
  } else {
    strip.append(step1, conn1, step2, conn2, step3);
  }

  return strip;
}
function renderHorizonTrack() {
  const track = missionElement("div", null, "mission-horizon-track");
  track.setAttribute("aria-hidden", "true");

  const hour = new Date().getHours();
  const isNight = hour < 6 || hour >= 18;

  const celestial = missionElement("div", null, `horizon-celestial ${isNight ? "celestial-night" : "celestial-day"}`);
  if (isNight) {
    const moon = missionElement("span", null, "pixel-moon");
    const star = missionElement("span", null, "pixel-star");
    celestial.append(moon, star);
  } else {
    const sun = missionElement("span", null, "pixel-sun");
    const rayT = missionElement("span", null, "sun-ray ray-t");
    const rayB = missionElement("span", null, "sun-ray ray-b");
    const rayL = missionElement("span", null, "sun-ray ray-l");
    const rayR = missionElement("span", null, "sun-ray ray-r");
    celestial.append(sun, rayT, rayB, rayL, rayR);
  }

  // Playful Pixel Butterfly Companion
  const butterfly = missionElement("div", null, "horizon-butterfly");
  const wingL = missionElement("span", null, "butterfly-wing wing-l");
  const bBody = missionElement("span", null, "butterfly-body");
  const wingR = missionElement("span", null, "butterfly-wing wing-r");
  butterfly.append(wingL, bBody, wingR);

  // Runner Unit (Translates along the horizon line)
  const runner = missionElement("div", null, "horizon-runner");
  const bobber = missionElement("div", null, "cat-bobber");
  const cat = missionElement("div", null, "horizon-cat");
  const tail = missionElement("span", null, "cat-tail");
  const body = missionElement("span", null, "cat-body");
  const head = missionElement("span", null, "cat-head");
  const earL = missionElement("span", null, "cat-ear ear-l");
  const earR = missionElement("span", null, "cat-ear ear-r");
  const eye = missionElement("span", null, "cat-eye");
  head.append(earL, earR, eye);

  const legBack = missionElement("span", null, "cat-leg leg-back");
  const legFront = missionElement("span", null, "cat-leg leg-front");
  const heart = missionElement("span", "❤", "cat-heart");

  cat.append(tail, body, head, legBack, legFront, heart);
  bobber.append(cat);
  runner.append(bobber);
  track.append(celestial, butterfly, runner);

  return track;
}
function renderCatPercher() {
  const percher = missionElement("div", null, "cat-button-percher");
  percher.id = "cat-button-percher";
  percher.setAttribute("aria-hidden", "true");

  // Retro Pixel Alarm Clock (Rings & vibrates when hovered to wake Chip up)
  const alarmClock = missionElement("div", null, "percher-alarm-clock");
  const bellL = missionElement("span", null, "alarm-bell bell-l");
  const dial = missionElement("span", null, "alarm-dial");
  const bellR = missionElement("span", null, "alarm-bell bell-r");
  const wave = missionElement("span", "⏰ REENG REENG!", "alarm-wave-text");
  alarmClock.append(bellL, dial, bellR, wave);

  // Alert Bubble: "! ỐI SẾP TỚI! 🙀"
  const alertBubble = missionElement("div", null, "percher-alert");
  alertBubble.append(missionElement("span", "⚡ ỐI SẾP TỚI! 🙀", "alert-bubble-text"));

  // Multi-State Narrative Thought Bubbles (Timed with the 28s cat misadventure cycle)
  const thoughtBubble = missionElement("div", null, "percher-thought");
  thoughtBubble.append(
    missionElement("span", "Nút này êm ghê... 🐾", "thought-msg msg-nap"),
    missionElement("span", "Khò... Ưỡn người ngủ tiếp... 😴", "thought-msg msg-roll"),
    missionElement("span", "ỐI ỐI TRƯỢT CHÂN RỒI! 🙀", "thought-msg msg-slip"),
    missionElement("span", "MÓC KỊP RỒI... ĐẠP LÊN! 💦🐾", "thought-msg msg-dangle"),
    missionElement("span", "Hú hồn... suýt dập mông =)) 😮‍💨", "thought-msg msg-safe"),
    missionElement("span", "Nắm gáy em chi dọ?! 🙀", "thought-msg msg-drag"),
    missionElement("span", "Á á á Sếp đừng ném emmm! 🙀🚀", "thought-msg msg-fling"),
    missionElement("span", "Thả em xuống bàn hả Sếp? 😺⌨️", "thought-msg msg-desk-target"),
    missionElement("span", "Cho em nằm ngủ tiếp hả Sếp? 😴🐾", "thought-msg msg-btn-target"),
    missionElement("span", "Em đang thám hiểm... 🐾", "thought-msg msg-standing-explore"),
    missionElement("span", "Chỗ này view đẹp ghê! 😸", "thought-msg msg-standing-view"),
    missionElement("span", "Em chào Sếp nha! 🐾✨", "thought-msg msg-standing-greet"),
    missionElement("span", "Đang tuần tra quanh trang web... 🐾", "thought-msg msg-pose-stand"),
    missionElement("span", "Ngồi đây quan sát Sếp làm việc 😸", "thought-msg msg-pose-sit"),
    missionElement("span", "Ưỡn người cái cho giãn gân cốt... 🧘🐾", "thought-msg msg-pose-stretch"),
    missionElement("span", "Phát hiện con bug... Chuẩn bị vồ! 🎯⚡", "thought-msg msg-pose-wiggle"),
    missionElement("span", "Rửa mặt liếm lông cho bảnh trai xíu ✨🐾", "thought-msg msg-pose-groom"),
    missionElement("span", "Chỗ này êm ghê... nằm phè một xíu 🥱", "thought-msg msg-pose-lie"),
    missionElement("span", "Rón rén đi dạo một vòng... 🐾", "thought-msg msg-pose-walk"),
    missionElement("span", "Ủa uôi... chỗ này là đâu dị? 🤪🐾", "thought-msg msg-pose-silly"),
    missionElement("span", "Mặt em có ngu đâu... em đang suy nghĩ đó! 😜", "thought-msg msg-silly-think"),
    missionElement("span", "Nằm đây canh cho Sếp! 🐾", "thought-msg msg-custom-rest")
  );

  // Sweat drops during panic slip
  const sweatBox = missionElement("div", null, "percher-sweat");
  sweatBox.append(
    missionElement("span", "💦", "sweat-drop s1"),
    missionElement("span", "💦", "sweat-drop s2")
  );

  // Sleep Zzz Particles
  const zzzBox = missionElement("div", null, "percher-zzz");
  zzzBox.append(
    missionElement("span", "z", "zzz z1"),
    missionElement("span", "z", "zzz z2"),
    missionElement("span", "Z", "zzz z3")
  );

  // Pixel Cat Figure
  const cat = missionElement("div", null, "percher-cat");

  // Tail (Dangles over button face)
  const tail = missionElement("div", null, "percher-tail");
  tail.append(
    missionElement("span", null, "tail-joint"),
    missionElement("span", null, "tail-tip")
  );

  // Loaf Body
  const body = missionElement("div", null, "percher-body");
  const fur = missionElement("span", null, "percher-fur-patch");
  body.append(fur);

  // Chest transition between head and body
  const chest = missionElement("span", null, "percher-chest");

  // Head with ears, glasses, eyes, nose, blep tongue, and whiskers
  const head = missionElement("div", null, "percher-head");
  const earL = missionElement("span", null, "percher-ear ear-l");
  const earR = missionElement("span", null, "percher-ear ear-r");
  const glasses = missionElement("span", null, "percher-glasses");
  const eyesSleepy = missionElement("span", null, "percher-eyes eyes-sleepy");
  const eyesShocked = missionElement("span", null, "percher-eyes eyes-shocked");
  const eyesAlert = missionElement("div", null, "percher-eyes eyes-alert");
  eyesAlert.append(
    missionElement("span", null, "eye-pupil eye-l"),
    missionElement("span", null, "eye-pupil eye-r")
  );
  const eyesSilly = missionElement("div", null, "percher-eyes eyes-silly");
  eyesSilly.append(
    missionElement("span", null, "silly-pupil eye-l"),
    missionElement("span", null, "silly-pupil eye-r")
  );
  const nose = missionElement("span", null, "percher-nose");
  const tongueBlep = missionElement("span", null, "percher-tongue tongue-blep");
  const whiskers = missionElement("div", null, "percher-whiskers");
  whiskers.append(
    missionElement("span", null, "whisker w-l1"),
    missionElement("span", null, "whisker w-l2"),
    missionElement("span", null, "whisker w-r1"),
    missionElement("span", null, "whisker w-r2")
  );
  head.append(earL, earR, glasses, eyesSleepy, eyesShocked, eyesAlert, eyesSilly, nose, tongueBlep, whiskers);

  // Claws hooked on ledge (Active during dangling / scramble)
  const claws = missionElement("div", null, "percher-claws");
  claws.append(
    missionElement("span", null, "claw claw-l"),
    missionElement("span", null, "claw claw-r")
  );

  // Scrambling / Pedaling Back Legs
  const scrambleLegs = missionElement("div", null, "percher-scramble-legs");
  scrambleLegs.append(
    missionElement("span", null, "scramble-leg leg-1"),
    missionElement("span", null, "scramble-leg leg-2")
  );

  // Front Paws (Loaf Mode)
  const paws = missionElement("div", null, "percher-paws");
  const pawL = missionElement("span", null, "percher-paw paw-l");
  const pawR = missionElement("span", null, "percher-paw paw-r");
  paws.append(pawL, pawR);

  // Natural Feline Legs & Anatomy (Supports Sitting, Standing, Stretching, Wiggling, Grooming)
  const standingLegs = missionElement("div", null, "percher-standing-legs");
  const legFL = missionElement("span", null, "stand-leg leg-front-l");
  legFL.append(missionElement("span", null, "leg-thigh"), missionElement("span", null, "leg-foot"));
  const legFR = missionElement("span", null, "stand-leg leg-front-r");
  legFR.append(missionElement("span", null, "leg-thigh"), missionElement("span", null, "leg-foot"));
  const legBL = missionElement("span", null, "stand-leg leg-back-l");
  legBL.append(missionElement("span", null, "leg-thigh"), missionElement("span", null, "leg-foot"));
  const legBR = missionElement("span", null, "stand-leg leg-back-r");
  legBR.append(missionElement("span", null, "leg-thigh"), missionElement("span", null, "leg-foot"));
  standingLegs.append(legFL, legFR, legBL, legBR);

  cat.append(tail, body, chest, head, paws, scrambleLegs, standingLegs);
  percher.append(alarmClock, alertBubble, thoughtBubble, sweatBox, zzzBox, claws, cat);

  return percher;
}
function renderMissionOverview(data, target) {
  // 1. Executive Brief Hero
  const lead = missionElement("div", null, "mission-brief mission-hero");
  const metaRow = missionElement("div", null, "mission-hero-meta");
  metaRow.append(
    missionElement("span", data.project.name, "eyebrow project-name"),
    missionElement("span", missionCopy("● Đang hoạt động", "● Active"), "status good")
  );
  
  const missionText = data.project.mission || missionCopy("Mục tiêu dự án chưa có thông tin đủ rõ.", "A clear project mission is not yet available.");
  const titleWrapper = missionElement("div", null, "mission-title-box");
  const titleHeading = missionElement("h2", missionText, "mission-main-title");
  titleWrapper.append(titleHeading);
  
  const guideTrigger = missionButton("Hiểu dự án trong 1 phút", "Understand this project in 1 minute", () => {
    missionGuideStep = 0;
    renderMission(missionView);
    document.querySelector("#mission-guide-heading")?.focus();
  }, "mission-guide-trigger primary-button");
  guideTrigger.id = "mission-start-guide";

  const guideBox = missionElement("div", null, "mission-guide-box");
  const catPercher = renderCatPercher();
  guideBox.append(guideTrigger, catPercher);
  
  lead.append(metaRow, titleWrapper, guideBox, renderHorizonTrack());
  target.append(lead);

  // 2. Visual Journey Strip (P1)
  target.append(renderJourneyStrip(data));

  // 3. Status Grid (P3, P4, P5, P6)
  const statusGrid = missionElement("div", null, "mission-status-grid");
  
  // Card A: Trọng tâm bây giờ (P3)
  const focusCard = missionElement("section", null, "status-card card-focus");
  focusCard.append(missionElement("h3", missionCopy("Trọng tâm bây giờ", "Current focus")));
  focusCard.append(missionElement("p", data.initiative || missionCopy("Đang hoàn thiện các hạng mục theo kế hoạch.", "Completing planned work."), "focus-text"));
  focusCard.append(missionElement("p", `${missionCopy("Vị trí:", "Position:")} ${missionCurrentPosition(data)}`, "muted sub-fact"));
  statusGrid.append(focusCard);

  // Card B: Vai trò của bạn (P4)
  const roleCard = missionElement("section", null, "status-card card-role");
  roleCard.append(missionElement("h3", missionCopy("Bạn có cần quyết định?", "Do you need to decide?")));
  roleCard.append(missionElement("p", missionOwnerAction(data), "role-decision"));
  roleCard.append(missionElement("p", missionOwnerParticipation(data), "muted role-participation"));
  statusGrid.append(roleCard);

  // Card C: Ai đang giữ việc? (P5)
  const turnCard = missionElement("section", null, "status-card card-turn");
  turnCard.append(missionElement("h3", missionCopy("Giờ đang chờ ai?", "Who has the next turn?")));
  turnCard.append(missionElement("p", missionWhoHasTheBall(data), "turn-text"));
  statusGrid.append(turnCard);

  // Card D: Điều cần chú ý / Rủi ro (P6)
  const attentionCard = missionElement("section", null, "status-card card-attention");
  attentionCard.append(missionElement("h3", missionCopy("Điều gì cần chú ý?", "What needs attention?")));
  attentionCard.append(missionElement("p", missionAttention(data), "attention-text"));
  statusGrid.append(attentionCard);

  target.append(statusGrid);

  // 4. Context & Milestones Grid (P7, P8)
  const contextGrid = missionElement("div", null, "mission-context-grid");
  
  // Milestones Card
  const recentSection = missionElement("section", null, "context-card card-milestones");
  recentSection.append(missionElement("h3", missionCopy("Vừa hoàn tất", "Recently completed")));
  recentSection.append(missionList((data.recent || []).map(item => item.title), missionCopy("Chưa có cột mốc gần đây đủ bằng chứng để hiển thị.", "No recent milestone is sufficiently evidenced for display.")));
  contextGrid.append(recentSection);

  // Next & Later Card
  const nextSection = missionElement("section", null, "context-card card-next-later");
  nextSection.append(missionElement("h3", missionCopy("Tiếp theo & Sau đó", "Next & Later")));
  const nextList = missionElement("ul", null, "mission-list");
  if (data.next) {
    const liNext = missionElement("li");
    liNext.append(missionElement("strong", missionCopy("Tiếp theo: ", "Next: ")), missionElement("span", data.next));
    nextList.append(liNext);
  }
  if (data.later) {
    const liLater = missionElement("li");
    liLater.append(missionElement("strong", missionCopy("Sau đó: ", "Later: ")), missionElement("span", data.later));
    nextList.append(liLater);
  }
  if (!nextList.children.length) {
    nextSection.append(missionElement("p", missionMissing(), "muted"));
  } else {
    nextSection.append(nextList);
  }
  contextGrid.append(nextSection);

  target.append(contextGrid);

  // 5. Data Quality (P9)
  const quality = missionElement("aside", null, "mission-quality");
  const qTitle = missionElement("strong", missionCopy("Chất lượng thông tin", "Information quality"));
  const qDesc = missionElement("span", ` · ${missionQuality(data)}`);
  const qTime = missionElement("span", "");
  const observed = new Date(data.diagnostics?.observed_to);
  if (Number.isFinite(observed.getTime())) {
    qTime.textContent = ` · ${missionCopy("Đọc lúc ", "Read at ") + observed.toLocaleTimeString(language === "en" ? "en-GB" : "vi-VN", {hour:"2-digit",minute:"2-digit"})}`;
  }
  const qNote = missionElement("p", missionCopy("Độ cập nhật của thông tin không phải kết luận dự án tốt hay xấu.", "Information freshness is not a verdict on project health."), "quality-note");
  quality.append(qTitle, qDesc, qTime, qNote);
  target.append(quality);

  missionSourceNotice(target);
  renderMissionGuide(data, target);
}
function renderMissionGuide(data, target) {
  if (missionGuideStep < 0) return;
  const steps = [
    ["Mục tiêu", "Mission", data.project.mission, missionCopy("Dự án nhằm giải quyết vấn đề gì và tạo ra giá trị gì cho người dùng.", "What problem this project solves and what value it creates.")],
    ["Lộ trình", "Journey", (data.stages || []).map(item => item.title).slice(0, 4).join(" → ") + ((data.stages || []).length > 4 ? missionCopy(" · Xem thêm trong Bản đồ dự án", " · Explore more in Project Map") : ""), missionCopy("Hành trình phát triển qua các giai đoạn từ mở đầu đến đích đến.", "Development roadmap across stages from beginning to completion.")],
    ["Vị trí hiện tại", "Current position", missionCurrentPosition(data), missionCopy("Chính xác dự án đang dừng lại ở giai đoạn nào trên lộ trình.", "Exactly which stage the project is currently positioned in.")],
    ["Công việc hiện tại", "Current work", data.initiative, missionCopy("Trọng tâm công việc đang được triển khai ngay lúc này.", "The exact focus and initiative being executed right now.")],
    ["Vai trò của bạn", "Your action", `${missionOwnerAction(data)} ${missionOwnerParticipation(data)}`, missionCopy("Bạn có cần đưa ra quyết định hoặc tham gia đánh giá gì không.", "Whether a decision or review is expected from you.")],
    ["Bước tiếp theo", "Next step", `${data.next || missionMissing()}${data.later ? ` · ${missionCopy("Sau đó:", "Later:")} ${data.later}` : ""}`, missionCopy("Điều gì sẽ diễn ra tiếp theo sau khi công việc hiện tại hoàn thành.", "What will take place after the current work completes.")]
  ];
  
  const overlay = missionElement("div", null, "mission-guide-overlay");
  overlay.setAttribute("role", "dialog");
  overlay.setAttribute("aria-modal", "true");
  overlay.setAttribute("aria-labelledby", "mission-guide-heading");

  const panel = missionElement("section", null, "mission-guide mission-guide-modal");
  panel.setAttribute("aria-label", missionCopy("Hiểu dự án trong 1 phút", "Understand this project in 1 minute"));
  
  // Modal Header
  const [vi, en, content, hint] = steps[missionGuideStep];
  const header = missionElement("div", null, "mission-guide-header");
  const heading = missionElement("h3", `${missionGuideStep + 1}/6 · ${missionCopy(vi, en)}`);
  heading.id = "mission-guide-heading";
  heading.tabIndex = -1;
  
  const closeBtn = missionButton("✕", "✕", () => {
    missionGuideStep = -1;
    renderMission(missionView);
    target.querySelector(".mission-guide-trigger")?.focus();
  }, "mission-guide-close");
  closeBtn.setAttribute("aria-label", missionCopy("Đóng hướng dẫn", "Close guide"));
  header.append(heading, closeBtn);

  // Stepper Indicator (G6)
  const stepper = missionElement("div", null, "mission-guide-stepper");
  for (let i = 0; i < 6; i++) {
    const dot = missionElement("span", `${i + 1}`, `guide-step-dot ${i === missionGuideStep ? "active" : i < missionGuideStep ? "done" : ""}`);
    dot.setAttribute("aria-hidden", "true");
    stepper.append(dot);
  }

  // Modal Body (G3, G4, G5)
  const body = missionElement("div", null, "mission-guide-body");
  if (hint) body.append(missionElement("p", hint, "guide-step-hint"));

  // Special visual treatment for Step 2 (Journey) (G4)
  if (missionGuideStep === 1 && Array.isArray(data.stages) && data.stages.length) {
    const chips = missionElement("div", null, "guide-stages-chips");
    data.stages.slice(0, 5).forEach((s, idx) => {
      const chip = missionElement("div", null, `guide-stage-chip ${s.state}`);
      chip.append(missionElement("span", `${idx + 1}. ${s.title}`), missionElement("small", missionStatus(s.state)));
      chips.append(chip);
    });
    body.append(chips);
  }

  body.append(missionElement("div", content || missionMissing(), "guide-step-content"));

  // Modal Controls
  const move = step => {
    missionGuideStep = step;
    renderMission(missionView);
    document.querySelector("#mission-guide-heading")?.focus();
  };
  
  const controls = missionElement("div", null, "mission-guide-controls");
  const navGroup = missionElement("div", null, "row");
  
  if (missionGuideStep > 0) {
    navGroup.append(missionButton("← Trước", "← Previous", () => move(missionGuideStep - 1), "secondary"));
  }
  if (missionGuideStep < 5) {
    navGroup.append(missionButton("Tiếp →", "Next →", () => move(missionGuideStep + 1), "primary-button"));
  }
  
  const exitButton = missionButton("Đóng hướng dẫn", "Close guide", () => {
    missionGuideStep = -1;
    renderMission(missionView);
    target.querySelector(".mission-guide-trigger")?.focus();
  }, "secondary mission-guide-exit");

  controls.append(navGroup, exitButton);
  panel.append(header, stepper, body, controls);
  overlay.append(panel);

  // Esc key listener
  overlay.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      missionGuideStep = -1;
      renderMission(missionView);
      target.querySelector(".mission-guide-trigger")?.focus();
    }
  });

  target.append(overlay);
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
