(function () {
  "use strict";

  var form = document.getElementById("todo-form");
  var list = document.getElementById("todo-list");
  if (!form || !list) return;

  var csrfEl = document.querySelector("[name=csrfmiddlewaretoken]");
  var csrf = csrfEl ? csrfEl.value : "";
  var titleInput = document.getElementById("todo-title");
  var countEl = document.getElementById("todo-count");

  function post(url, payload) {
    return fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrf
      },
      body: JSON.stringify(payload || {})
    }).then(function (response) {
      return response.json();
    });
  }

  function updateCount() {
    if (!countEl) return;
    var rows = list.querySelectorAll(".todo-item");
    var checked = list.querySelectorAll(".todo-check:checked");
    countEl.textContent = checked.length + " / " + rows.length + " done";
  }

  function applyStrike(row, completed) {
    var name = row.querySelector(".todo-title");
    if (name) {
      name.style.textDecoration = completed ? "line-through" : "none";
      name.style.opacity = completed ? "0.55" : "1";
    }
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();

    var title = titleInput.value.trim();
    if (!title) return;

    post("/api/todo/add", { title: title }).then(function (result) {
      if (result.error) {
        alert(result.error);
        return;
      }
      window.location.reload();
    });
  });

  list.addEventListener("change", function (event) {
    if (!event.target.classList.contains("todo-check")) return;

    var row = event.target.closest(".todo-item");
    post("/api/todo/toggle", { id: row.dataset.id }).then(function (result) {
      if (result.error) {
        alert(result.error);
        return;
      }
      applyStrike(row, result.completed);
      updateCount();
    });
  });

  list.addEventListener("click", function (event) {
    if (!event.target.classList.contains("todo-delete")) return;

    var row = event.target.closest(".todo-item");
    post("/api/todo/delete", { id: row.dataset.id }).then(function () {
      row.remove();
      updateCount();
    });
  });

  updateCount();
})();
