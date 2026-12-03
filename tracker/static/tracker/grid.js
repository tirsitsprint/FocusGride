(function () {
  "use strict";

  var grid = document.getElementById("grid");
  if (!grid) return;

  var summary = document.getElementById("grid-summary");
  var kind = grid.dataset.kind || "focus";

  // Fraction -> colour level (matches the 1/6 .. 6/6 scale in the menu key)
  function fractionLevel(done, total) {
    if (!total) return "k0";
    var r = done / total;
    if (r >= 1) return "k6";
    if (r >= 0.83) return "k5";
    if (r >= 0.67) return "k4";
    if (r >= 0.5) return "k3";
    if (r >= 0.33) return "k2";
    if (r >= 0.17) return "k1";
    return "k0";
  }

  // Minutes -> colour level (GitHub-style green scale)
  function focusLevel(min) {
    if (min <= 0) return "l0";
    if (min <= 24) return "l1";
    if (min <= 49) return "l2";
    if (min <= 99) return "l3";
    return "l4";
  }

  function iso(d) {
    return d.toISOString().slice(0, 10);
  }

  function cellFor(key, row, isFuture) {
    var cell = document.createElement("div");
    cell.className = "grid-cell";

    if (isFuture) {
      cell.classList.add("grid-future");
      return cell;
    }

    var minutes = row.minutes || 0;
    var label;

    if (kind === "habits") {
      var hDone = row.habits_done || 0;
      var hTotal = row.habits_total || 0;
      cell.classList.add(fractionLevel(hDone, hTotal));
      label = hDone + "/" + hTotal + " habits done";
    } else if (kind === "todo") {
      var tDone = row.todo_done || 0;
      var tTotal = row.todo_total || 0;
      cell.classList.add(fractionLevel(tDone, tTotal));
      label = tDone + "/" + tTotal + " tasks done";
    } else {
      cell.classList.add(focusLevel(minutes));
      label = minutes + " min focused";
    }

    cell.title = key + " — " + label;
    return cell;
  }

  fetch("/api/grid?days=365")
    .then(function (r) { return r.json(); })
    .then(function (data) {
      var byDate = {};
      (data.data || []).forEach(function (row) { byDate[row.date] = row; });

      var today = new Date();
      var todayKey = iso(today);
      var start = new Date(today);
      start.setDate(start.getDate() - today.getDay() + 1 - 52 * 7);

      grid.innerHTML = "";
      var totalMinutes = 0;
      var activeDays = 0;

      for (var w = 0; w < 53; w++) {
        var col = document.createElement("div");
        col.className = "grid-col";

        for (var d = 0; d < 7; d++) {
          var date = new Date(start);
          date.setDate(start.getDate() + w * 7 + d);
          var key = iso(date);
          var row = byDate[key] || {};
          col.appendChild(cellFor(key, row, key > todayKey));

          if (row.minutes) totalMinutes += row.minutes;
          if ((row.habits_done || 0) > 0 || (row.todo_done || 0) > 0 || row.minutes) activeDays++;
        }

        grid.appendChild(col);
      }

      if (summary) {
        if (kind === "focus") {
          summary.textContent = totalMinutes + " minutes focused over " + activeDays + " active days in the last year.";
        } else {
          summary.textContent = activeDays + " active days in the last year. Hover any square for the exact count.";
        }
      }
    });
})();
