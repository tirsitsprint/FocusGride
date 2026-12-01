const csrfEl = document.querySelector("[name=csrfmiddlewaretoken]");
if (!csrfEl) return;          // script loaded on a page without the timer
const csrf = csrfEl.value;
