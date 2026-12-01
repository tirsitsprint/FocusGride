/* FocusGrid timer — the browser displays, the server remembers. */
(function () {
  "use strict";

  const csrf = document.querySelector("[name=csrfmiddlewaretoken]").value;

  const el = {
    display: document.getElementById("display"),
    taskName: document.getElementById("task-name"),
    taskMeta: document.getElementById("task-meta"),
    btnStart: document.getElementById("btn-start"),
    btnPause: document.getElementById("btn-pause"),
    btnResume: document.getElementById("btn-resume"),
    btnFinish: document.getElementById("btn-finish"),
    form: document.getElementById("start-form"),
  };

  let current = null;      // the session object from the server
  let ticker = null;       // the setInterval handle

  // ---------- network helpers ----------

  async function post(url, payload) {
    const res = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrf,
      },
      body: JSON.stringify(payload || {}),
    });
    return res.json();
  }

  async function get(url) {
    const res = await fetch(url);
    return res.json();
  }

  // ---------- time maths ----------

  function elapsedNow(session) {
    // Banked time + time since the current run started.
    let seconds = session.elapsed_seconds;
    if (session.last_resumed_at) {
      const since = Math.floor((Date.now() - new Date(session.last_resumed_at).getTime()) / 1000);
      seconds += Math.max(0, since);
    }
    return seconds;
  }

  function format(totalSeconds) {
    const h = Math.floor(totalSeconds / 3600);
    const m = Math.floor((totalSeconds % 3600) / 60);
    const s = totalSeconds % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return `${pad(h)}:${pad(m)}:${pad(s)}`;
  }

  // ---------- rendering ----------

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
    el.taskMeta.textContent =
      `${current.category_display} · planned ${current.planned_minutes} min`;

    const running = !!current.last_resumed_at && !current.ended_at;
    const paused = !running && !current.ended_at;

    el.btnStart.hidden = !paused && !current.ended_at;
    el.btnPause.hidden = !running;
    el.btnResume.hidden = !paused;
    el.btnFinish.hidden = current.ended_at;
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

  async function apply(session) {
    current = session;
    render();
  }

  // ---------- actions ----------

  el.form.addEventListener("submit", async function (event) {
    event.preventDefault();
    const data = {
      task_name: document.getElementById("task_name").value,
      category: document.getElementById("category").value,
      planned_minutes: parseInt(document.getElementById("planned_minutes").value, 10),
    };
    const session = await post("/api/session/start", data);
    if (session.error) {
      alert(session.error);
      return;
    }
    await apply(session);
    startTicking();
  });

  el.btnPause.addEventListener("click", async function () {
    await apply(await post(`/api/session/${current.id}/pause`));
  });

  el.btnResume.addEventListener("click", async function () {
    await apply(await post(`/api/session/${current.id}/resume`));
  });

  el.btnFinish.addEventListener("click", async function () {
    const session = await post(`/api/session/${current.id}/finish`);
    await apply(session);
    if (ticker) clearInterval(ticker);
  });

  // ---------- boot ----------

  async function boot() {
    const data = await get("/api/session/active");
    await apply(data.session);
    startTicking();
    // Re-sync with the server every 15s so the display can't drift.
    setInterval(async function () {
      if (current && current.last_resumed_at) {
        const fresh = await get("/api/session/active");
        if (fresh.session) await apply(fresh.session);
      }
    }, 15000);
  }

  boot();
})();
