const ticket = document.getElementById("ticket");
if (ticket) {
  const ref = ticket.dataset.ref;
  const departmentId = Number(ticket.dataset.department);
  let lastStatus = ticket.dataset.status;
  let lastAhead = Number(document.getElementById("people-ahead").textContent);
  let alertsOn = localStorage.getItem("careline-alerts") === "1";

  const notifyButton = document.getElementById("notify-btn");
  const notifyNote = document.getElementById("notify-note");

  function note(text) {
    if (notifyNote) notifyNote.textContent = text;
  }

  if (alertsOn && "Notification" in window && Notification.permission === "granted") {
    note("Alerts are on for this browser.");
  }

  notifyButton?.addEventListener("click", async () => {
    if (!("Notification" in window)) {
      note("This browser does not support alerts.");
      return;
    }
    const permission = await Notification.requestPermission();
    if (permission === "granted") {
      alertsOn = true;
      localStorage.setItem("careline-alerts", "1");
      note("Alerts are on. Keep this tab open.");
    } else {
      note("Alerts stay off until the browser allows them.");
    }
  });

  function notify(title, body) {
    if (!alertsOn || !("Notification" in window) || Notification.permission !== "granted") return;
    const item = new Notification(title, { body });
    item.onclick = () => window.focus();
  }

  function render(visit) {
    document.getElementById("token-code").textContent = visit.token_code;
    document.getElementById("department-name").textContent = visit.department.name;
    document.getElementById("service-name").textContent = visit.service.name + " · " + visit.department.floor;
    document.getElementById("now-serving").textContent = visit.now_serving || "—";
    document.getElementById("people-ahead").textContent = visit.people_ahead;
    document.getElementById("eta").textContent = visit.status === "waiting"
      ? window.Careline.minutes(visit.estimated_minutes)
      : "—";
    document.getElementById("progress-fill").style.width = visit.progress + "%";
    document.getElementById("patient-name").textContent = visit.patient_name;
    document.getElementById("joined-at").textContent = visit.joined_at;

    const pill = document.getElementById("status-pill");
    pill.textContent = visit.status_label;
    pill.className = "status status-" + visit.status;

    const place = document.getElementById("place-label");
    if (visit.status === "waiting") {
      place.textContent = "You are " + visit.place + " in this line";
    } else if (visit.status === "serving") {
      place.textContent = "Please come to the desk";
    } else {
      place.textContent = "This visit is closed";
    }

    document.getElementById("priority-flag").classList.toggle("is-hidden", !visit.is_priority);
    document.getElementById("cancel-form").hidden = !visit.can_cancel;
    document.getElementById("cancel-note").hidden = visit.can_cancel;

    if (lastStatus !== "serving" && visit.status === "serving") {
      notify("Careline · " + visit.token_code, "It is your turn. Please come to " + visit.department.name + ".");
    } else if (visit.status === "waiting" && lastAhead > 1 && visit.people_ahead <= 1) {
      notify("Careline · " + visit.token_code, "You are next, or one person is ahead of you.");
    }
    lastStatus = visit.status;
    lastAhead = visit.people_ahead;
    ticket.dataset.status = visit.status;
  }

  async function refresh() {
    try {
      const response = await fetch("/api/visits/" + ref);
      const data = await response.json();
      if (data.ok) render(data.visit);
    } catch (_error) {
      window.Careline.toast("The live queue could not refresh.", "error");
    }
  }

  if (window.io) {
    const socket = io();
    socket.on("queue_changed", (message) => {
      if (Number(message.department_id) === departmentId) refresh();
    });
  }
  setInterval(refresh, 20000);
}
