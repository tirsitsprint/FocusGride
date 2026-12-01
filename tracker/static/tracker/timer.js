(function () {
  "use strict";
  const csrfEl = document.querySelector("[name=csrfmiddlewaretoken]");
  if (!csrfEl) return;
  const csrf = csrfEl.value;
  const el = {
    display: document.getElementById("display"),
    taskName: document.getElementById("task-name"),
    taskMeta: document.getElementById("task-meta"),
    btnStart: document.getElementById("btn-start"),
    btnPause: document.getElementById("btn-pause"),
    btnResume: document.getElementById("btn-resume"),
    btnFinish: document.getElementById("btn-finish"),
    form: document.getElementById("start-form")
  };
  if (!el.display) return;
  let current = null;
  let ticker = null;
  async function post(url, payload) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
      body: JSON.stringify(payload || {})
    });
    return res.json();
  }
  async function get(url) {
    const res = await fetch(url);
    return res.json();
  }
  function elapsedNow(s) {
    let seconds = s.elapsed_seconds;
    if (s.last_resumed_at) {
      const since = Math.floor((Date.now() - new Date(s.last_resumed_at).getTime()) / 1000);
      seconds += Math.max(0, since);
    }
    return seconds;
  }
  function format(total) {
    const h = Math.floor(total / 3600);
    const m = Math.floor((total % 3600) / 60);
    const sec = total % 60;
    const pad = function (n) { return String(n).padStart(2, "0"); };
    return pad(h) + ":" + pad(m) + ":" + pad(sec);
  }
  function render() {
    if (!current) {
      el.display.textContent = "00:00:00";
      el.taskName.textContent = "No session running";
      el.taskMeta.textContent = "";
      el.btnStart.hidden = false;
      el.btnPause.hidden = true;
      el.btnResume.hidden = true;
      el.btnFinish.hidden = true;
      return;
    }
    el.display.textContent = format(elapsedNow(current));
    el.taskName.textContent = current.task_name;
    el.taskMeta.textContent = current.category_display + " - planned " + current.planned_minutes + " min";
    const running = !!current.last_resumed_at && !current.ended_at;
    const paused = !running && !current.ended_at;
    el.btnStart.hidden = !paused;
    el.btnPause.hidden = !running;
    el.btnResume.hidden = !paused;
    el.btnFinish.hidden = !!current.ended_at;
  }
  function tick() {
    if (current && current.last_resumed_at && !current.ended_at) {
      el.display.textContent = format(elapsedNow(current));
    }
  }
  function startTicking() {
    if (ticker) clearInterval(ticker);
    ticker = setInterval(tick, 1000);
  }
  async function apply(session) { current = session; render(); }
  el.form.addEventListener("submit", async function (event) {
    event.preventDefault();
    const data = {
      task_name: document.getElementById("task_name").value,
      category: document.getElementById("category").value,
      planned_minutes: parseInt(document.getElementById("planned_minutes").value, 10)
    };
    const session = await post("/api/session/start", data);
    if (session.error) { alert(session.error); return; }
    await apply(session);
    startTicking();
  });
  el.btnPause.addEventListener("click", async function () {
    await apply(await post("/api/session/" + current.id + "/pause"));
  });
  el.btnResume.addEventListener("click", async function () {
    await apply(await post("/api/session/" + current.id + "/resume"));
  });
  el.btnFinish.addEventListener("click", async function () {
    await apply(await post("/api/session/" + current.id + "/finish"));
    if (ticker) clearInterval(ticker);
  });
  async function boot() {
    const data = await get("/api/session/active");
    await apply(data.session);
    startTicking();
    setInterval(async function () {
      if (current && current.last_resumed_at) {
        const fresh = await get("/api/session/active");
        if (fresh.session) await apply(fresh.session);
      }
    }, 15000);
  }
  boot();
})();
