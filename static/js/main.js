window.Careline = {
  csrf() {
    const tag = document.querySelector('meta[name="csrf-token"]');
    return tag ? tag.content : "";
  },
  esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, (char) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    }[char]));
  },
  toast(message, kind) {
    const stack = document.getElementById("toast-stack");
    if (!stack || !message) return;
    const item = document.createElement("div");
    item.className = "toast" + (kind === "error" ? " toast-error" : "");
    item.textContent = message;
    stack.appendChild(item);
    setTimeout(() => item.remove(), 4200);
  },
  minutes(value) {
    const minutes = Math.round(Number(value) || 0);
    if (minutes <= 0) return "Under a minute";
    if (minutes < 60) return minutes + " min";
    const hours = Math.floor(minutes / 60);
    const rest = minutes % 60;
    return rest ? hours + " hr " + rest + " min" : hours + " hr";
  },
};

const toggle = document.querySelector(".nav-toggle");
const nav = document.getElementById("site-nav");
if (toggle && nav) {
  toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
  });
}

document.querySelectorAll("form[data-lock]").forEach((form) => {
  form.addEventListener("submit", () => {
    const button = form.querySelector("button[type='submit']");
    if (button) {
      button.disabled = true;
      button.dataset.label = button.textContent;
      button.textContent = "Please wait…";
    }
  });
});

document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (!window.confirm(form.dataset.confirm)) event.preventDefault();
  });
});
