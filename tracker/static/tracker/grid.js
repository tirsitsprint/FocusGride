(function () {
  "use strict";
  const grid = document.getElementById("grid");
  if (!grid) return;
  const summary = document.getElementById("grid-summary");
  const LEVELS = [
    { max: 0, cls: "l0", label: "no focus" },
    { max: 24, cls: "l1", label: "a little" },
    { max: 49, cls: "l2", label: "some" },
    { max: 99, cls: "l3", label: "a lot" },
    { max: Infinity, cls: "l4", label: "a full day" }
  ];
  function levelFor(m) {
    for (let i = 0; i < LEVELS.length; i++) { if (m <= LEVELS[i].max) return LEVELS[i]; }
    return LEVELS[LEVELS.length - 1];
  }
  function iso(d) { return d.toISOString().slice(0, 10); }
  async function build() {
    const res = await fetch("/api/grid?days=365");
    const data = await res.json();
    const byDate = {};
    data.data.forEach(function (r) { byDate[r.date] = r.minutes; });
    const today = new Date();
    const start = new Date(today);
    start.setDate(start.getDate() - today.getDay() + 1 - 52 * 7);
    grid.innerHTML = "";
    let total = 0, activeDays = 0;
    for (let w = 0; w < 53; w++) {
      const col = document.createElement("div");
      col.className = "grid-col";
      for (let d = 0; d < 7; d++) {
        const date = new Date(start);
        date.setDate(start.getDate() + w * 7 + d);
        const key = iso(date);
        const cell = document.createElement("div");
        cell.className = "grid-cell";
        if (key > iso(today)) {
          cell.classList.add("grid-future");
        } else {
          const minutes = byDate[key] || 0;
          const level = levelFor(minutes);
          cell.classList.add(level.cls);
          cell.title = key + " - " + minutes + " min (" + level.label + ")";
          total += minutes;
          if (minutes > 0) activeDays++;
        }
        col.appendChild(cell);
      }
      grid.appendChild(col);
    }
    summary.textContent = total + " minutes focused over " + activeDays + " active days in the last year.";
  }
  build();
})();
