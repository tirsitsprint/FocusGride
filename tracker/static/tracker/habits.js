(function () {
  "use strict";
  const list = document.getElementById("habit-list");
  if (!list) return;
  const strip = document.getElementById("habit-strip");
  const csrfEl = document.querySelector("[name=csrfmiddlewaretoken]");
  const csrf = csrfEl ? csrfEl.value : null;
  const LABELS = { done: "✓ done", partial: "◐ partial", missed: "✗ missed" };
  async function setStatus(habitId, status) {
    const res = await fetch("/api/habits/log", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
      body: JSON.stringify({ habit_id: habitId, status: status })
    });
    if (!res.ok) {
      const err = await res.json().catch(function () { return {}; });
      alert(err.error || "Could not save that habit.");
      return null;
    }
    return res.json();
  }
  function paint(row, status) {
    const label = row.querySelector(".habit-status");
    label.textContent = LABELS[status] || "-";
    label.dataset.status = status;
    row.querySelectorAll(".chip").forEach(function (chip) {
      chip.classList.toggle("active", chip.dataset.status === status);
    });
  }
  list.addEventListener("click", async function (event) {
    const chip = event.target.closest(".chip");
    if (!chip) return;
    const row = chip.closest(".habit-row");
    const saved = await setStatus(row.dataset.habitId, chip.dataset.status);
    if (saved) paint(row, chip.dataset.status);
  });
  async function loadStrip() {
    if (!strip) return;
    const res = await fetch("/api/habits/history?days=30");
    const data = await res.json();
    const habits = data.habits;
    strip.innerHTML = "";
    for (let i = 29; i >= 0; i--) {
      const d = new Date();
      d.setDate(d.getDate() - i);
      const iso = d.toISOString().slice(0, 10);
      const day = data.logs.filter(function (l) { return l.date === iso; });
      const doneCount = day.filter(function (s) { return s.status === "done"; }).length;
      const cell = document.createElement("div");
      cell.className = "strip-cell";
      cell.title = iso + " - " + doneCount + "/" + habits.length + " done";
      cell.textContent = doneCount > 0 ? doneCount : "";
      if (habits.length > 0 && doneCount === habits.length) cell.classList.add("strip-full");
      strip.appendChild(cell);
    }
  }
  loadStrip();
})();
