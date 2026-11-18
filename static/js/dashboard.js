const desk = document.getElementById("desk");
if (desk) {
  const state = {
    departmentId: localStorage.getItem("careline-department") || "",
    status: "waiting",
    query: "",
    canPrioritize: desk.dataset.canPrioritize === "1",
    allowAll: localStorage.getItem("careline-department") === "",
  };

  const title = document.getElementById("desk-title");
  const serveBox = document.getElementById("serve-box");
  const help = document.getElementById("action-help");
  const body = document.getElementById("queue-body");
  const empty = document.getElementById("queue-empty");
  const activity = document.getElementById("activity-list");
  const switcher = document.getElementById("dept-switch");

  function clock(stamp) {
    return stamp ? stamp.slice(11, 16) : "—";
  }

  async function loadBoard() {
    const params = new URLSearchParams({
      department_id: state.departmentId,
      status: state.status,
      q: state.query,
    });
    const response = await fetch("/admin/api/overview?" + params.toString());
    if (response.status === 401) {
      window.location = "/admin/login";
      return;
    }
    const data = await response.json();
    render(data);
  }

  function render(data) {
    const stats = data.stats;
    document.getElementById("kpi-registered").textContent = stats.registered;
    document.getElementById("kpi-waiting").textContent = stats.waiting;
    document.getElementById("kpi-serving").textContent = stats.serving;
    document.getElementById("kpi-completed").textContent = stats.completed_today;
    document.getElementById("kpi-wait").textContent = stats.average_wait == null ? "—" : stats.average_wait + " min";

    switcher.innerHTML = "";
    const all = document.createElement("button");
    all.type = "button";
    all.innerHTML = "<strong>All departments</strong><small>Search across the centre</small>";
    all.classList.toggle("is-active", !state.departmentId);
    all.addEventListener("click", () => choose("", true));
    switcher.appendChild(all);

    let currentName = "All departments";
    data.departments.forEach((department) => {
      const button = document.createElement("button");
      button.type = "button";
      button.innerHTML = "<strong>" + window.Careline.esc(department.name) + "</strong><small>"
        + department.waiting + " waiting"
        + (department.now_serving ? " · " + window.Careline.esc(department.now_serving) : "")
        + "</small>";
      if (String(department.id) === String(state.departmentId)) {
        button.classList.add("is-active");
        currentName = department.name;
      }
      button.addEventListener("click", () => choose(String(department.id), true));
      switcher.appendChild(button);
    });
    title.textContent = currentName;

    if (!state.departmentId) {
      serveBox.innerHTML = "<p>Select a department to call, skip, or complete a token.</p>";
    } else if (!data.serving) {
      serveBox.innerHTML = "<p class='eyebrow'>Counter is free</p><p class='token mono'>—</p><p>" + data.waiting_count + " patient" + (data.waiting_count === 1 ? "" : "s") + " waiting.</p>";
    } else {
      const serving = data.serving;
      serveBox.innerHTML = "<p class='eyebrow'>" + window.Careline.esc(serving.department.name) + "</p>"
        + "<p class='token mono'>" + window.Careline.esc(serving.token_code) + "</p>"
        + "<p>" + window.Careline.esc(serving.patient_name) + " · " + window.Careline.esc(serving.service.name) + "</p>"
        + (serving.is_priority ? "<p>Priority visit</p>" : "");
    }

    document.getElementById("call-next").disabled = !data.actions.can_call;
    document.getElementById("skip-token").disabled = !data.actions.can_skip;
    document.getElementById("complete-service").disabled = !data.actions.can_complete;
    help.textContent = data.actions.needs_department
      ? "Choose a department to run the counter."
      : "Call next finishes the current visit, then calls the following token. Complete leaves the counter free.";

    body.innerHTML = "";
    data.queue.forEach((row) => {
      const tr = document.createElement("tr");
      const priority = row.is_priority ? " <span class='status status-skipped'>Priority</span>" : "";
      const priorityButton = row.status !== "waiting" ? "" : (state.canPrioritize
        ? "<button class='linkish' data-priority='" + window.Careline.esc(row.public_ref) + "'>"
          + (row.is_priority ? "Clear priority" : "Prioritise") + "</button>"
        : "<span class='fine'>Supervisor only</span>");
      tr.innerHTML = "<td class='mono'>" + window.Careline.esc(row.token_code) + priority + "</td>"
        + "<td>" + window.Careline.esc(row.patient_name) + "<br><span class='fine'>" + window.Careline.esc(row.mobile_masked) + "</span></td>"
        + "<td>" + window.Careline.esc(row.department_name) + "</td>"
        + "<td>" + window.Careline.esc(row.service_name) + "</td>"
        + "<td>" + (row.status === "waiting" ? row.people_ahead : "—") + "</td>"
        + "<td>" + (row.status === "waiting" ? window.Careline.minutes(row.estimated_minutes) : clock(row.called_at)) + "</td>"
        + "<td><span class='status status-" + window.Careline.esc(row.status) + "'>" + window.Careline.esc(row.status_label) + "</span></td>"
        + "<td class='row-actions'><button class='linkish' data-detail='" + window.Careline.esc(row.public_ref) + "'>Details</button>"
        + priorityButton + "</td>";
      body.appendChild(tr);
    });
    empty.hidden = data.queue.length > 0;

    activity.innerHTML = "";
    if (!data.activity.length) {
      activity.innerHTML = "<li>No desk activity yet.</li>";
    }
    data.activity.forEach((item) => {
      const li = document.createElement("li");
      li.innerHTML = "<strong class='mono'>" + window.Careline.esc(item.token_code) + "</strong> "
        + window.Careline.esc(item.detail)
        + "<br><small>" + window.Careline.esc(item.full_name) + " · " + window.Careline.esc(item.created_at) + "</small>";
      activity.appendChild(li);
    });

    if (!state.allowAll && !state.departmentId && data.departments.length) {
      const busiest = data.departments.slice().sort((a, b) => (b.serving - a.serving) || (b.waiting - a.waiting))[0];
      if (busiest && (busiest.waiting || busiest.serving)) {
        choose(String(busiest.id), false);
      }
    }
  }

  function choose(id, manual) {
    state.departmentId = id;
    if (manual) state.allowAll = id === "";
    localStorage.setItem("careline-department", id);
    return loadBoard().catch(() => window.Careline.toast("The board could not be loaded.", "error"));
  }

  async function act(url, payload) {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": window.Careline.csrf(),
      },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok || !data.ok) {
      window.Careline.toast(data.error || "That action did not go through.", "error");
      return;
    }
    window.Careline.toast(data.message, "success");
    loadBoard();
  }

  document.getElementById("call-next").addEventListener("click", () => {
    act("/admin/api/call-next", { department_id: Number(state.departmentId) });
  });
  document.getElementById("skip-token").addEventListener("click", () => {
    act("/admin/api/skip", { department_id: Number(state.departmentId) });
  });
  document.getElementById("complete-service").addEventListener("click", () => {
    act("/admin/api/complete", { department_id: Number(state.departmentId) });
  });

  body.addEventListener("click", (event) => {
    const detail = event.target.closest("[data-detail]");
    const priority = event.target.closest("[data-priority]");
    if (detail) openDetail(detail.dataset.detail);
    if (priority) {
      if (!state.canPrioritize) {
        window.Careline.toast("Your account cannot change priority. Sign in as a supervisor.", "error");
        return;
      }
      act("/admin/api/priority", { public_ref: priority.dataset.priority });
    }
  });

  async function openDetail(publicRef) {
    const response = await fetch("/admin/api/tokens/" + publicRef);
    const data = await response.json();
    if (!data.ok) {
      window.Careline.toast(data.error || "Patient details are unavailable.", "error");
      return;
    }
    const visit = data.visit;
    document.getElementById("detail-title").textContent = visit.token_code + " · " + visit.patient_name;
    const events = (visit.events || []).map((item) =>
      "<li><strong>" + window.Careline.esc(item.detail) + "</strong><br><span class='fine'>"
      + window.Careline.esc(item.created_at) + " · " + window.Careline.esc(item.actor) + "</span></li>"
    ).join("");
    document.getElementById("detail-body").innerHTML = "<dl class='meta-list'>"
      + "<div><dt>Mobile</dt><dd>" + window.Careline.esc(visit.mobile) + "</dd></div>"
      + "<div><dt>Department</dt><dd>" + window.Careline.esc(visit.department.name) + "</dd></div>"
      + "<div><dt>Service</dt><dd>" + window.Careline.esc(visit.service.name) + "</dd></div>"
      + "<div><dt>Status</dt><dd>" + window.Careline.esc(visit.status_label) + "</dd></div>"
      + "<div><dt>People ahead</dt><dd>" + visit.people_ahead + "</dd></div>"
      + "</dl><ol class='timeline'>" + events + "</ol>";
    document.getElementById("detail-modal").hidden = false;
  }

  document.getElementById("reset-open").addEventListener("click", () => {
    if (!state.departmentId) {
      window.Careline.toast("Choose a department before resetting its queue.", "error");
      return;
    }
    document.getElementById("reset-confirm").value = "";
    document.getElementById("reset-modal").hidden = false;
  });
  document.getElementById("reset-go").addEventListener("click", () => {
    const confirmText = document.getElementById("reset-confirm").value.trim();
    act("/admin/api/reset", { department_id: Number(state.departmentId), confirm: confirmText })
      .then(() => { document.getElementById("reset-modal").hidden = true; });
  });
  document.querySelectorAll("[data-close]").forEach((button) => {
    button.addEventListener("click", () => {
      document.getElementById(button.dataset.close).hidden = true;
    });
  });

  document.getElementById("status-chips").addEventListener("click", (event) => {
    const chip = event.target.closest(".chip");
    if (!chip) return;
    state.status = chip.dataset.status;
    document.querySelectorAll(".chip").forEach((item) => item.classList.toggle("is-active", item === chip));
    loadBoard();
  });

  let searchTimer;
  document.getElementById("queue-search").addEventListener("input", (event) => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      state.query = event.target.value.trim();
      loadBoard();
    }, 250);
  });

  if (window.io) {
    const socket = io();
    socket.on("queue_changed", () => loadBoard());
  }
  loadBoard().catch(() => window.Careline.toast("The board could not be loaded.", "error"));
}
