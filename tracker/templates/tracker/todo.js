@'
(function () {
  "use strict";
  var form = document.getElementById("todo-form");
  if (!form) return;
  var list = document.getElementById("todo-list");
  var csrfEl = document.querySelector("[name=csrfmiddlewaretoken]");
  var csrf = csrfEl ? csrfEl.value : "";

  function post(url, payload) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
      body: JSON.stringify(payload || {})
    }).then(function (r) { return r.json(); });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var input = document.getElementById("todo-title");
    var title = input.value.trim();
    if (!title) return;
    post("/api/todo/add", { title: title }).then(function (res) {
      if (res.error) { alert(res.error); return; }
      input.value = "";
      window.location.reload();
    });
  });

  list.addEventListener("change", function (e) {
    if (!e.target.classList.contains("todo-check")) return;
    var row = e.target.closest(".habit-row");
    post("/api/todo/toggle", { id: row.dataset.id }).then(function (res) {
      if (res.error) { alert(res.error); return; }
      var name = row.querySelector(".habit-name");
      name.style.textDecoration = res.completed ? "line-through" : "none";
      updateCount();
    });
  });

  list.addEventListener("click", function (e) {
    if (!e.target.classList.contains("todo-del")) return;
    var row = e.target.closest(".habit-row");
    post("/api/todo/delete", { id: row.dataset.id }).then(function () { window.location.reload(); });
  });

  function updateCount() {
    var rows = list.querySelectorAll(".habit-row");
    var done = list.querySelectorAll(".todo-check:checked").length;
    var el = document.getElementById("todo-count");
    if (el) el.textContent = done + " / " + rows.length + " done";
  }
  updateCount();
})();
'@ | Set-Content "$sta\todo.js" -Encoding UTF8
