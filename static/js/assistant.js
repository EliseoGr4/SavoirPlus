/* Savoir+ — assistant pédagogique (page dédiée et tiroir dans le cours). */
(function () {
  "use strict";
  var S = window.SAVOIR || {};

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  function escapeHtml(t) { var d = document.createElement("div"); d.textContent = t; return d.innerHTML.replace(/\n/g, "<br>"); }

  function initChat(chat) {
    var form = chat.querySelector("[data-chat-form]");
    var body = chat.querySelector("[data-chat-body]");
    var input = form.querySelector("textarea");
    var convField = form.querySelector("[name=conversation]");
    var button = form.querySelector("button[type=submit]");
    var title = chat.querySelector("[data-chat-title]");
    var quota = chat.querySelector("[data-quota]");
    var busy = false;

    function scroll() { body.scrollTop = body.scrollHeight; }
    scroll();

    function addUser(text) {
      var w = body.querySelector("[data-welcome]"); if (w) w.remove();
      body.appendChild(el("div", "msg user", escapeHtml(text)));
      scroll();
    }
    function addAssistant(message, isError) {
      var box = el("div", "msg assistant" + (isError ? " error" : ""));
      box.appendChild(el("div", "who", chat.getAttribute("data-who")));
      box.appendChild(el("div", "text", isError ? "<p>" + escapeHtml(message) + "</p>" : message.html));
      if (!isError && message.sources && message.sources.length) {
        var src = el("div", "sources");
        message.sources.forEach(function (s) {
          var a = el("a", null, '<svg class="icon sm" aria-hidden="true"><use href="#i-arrow-up-right"></use></svg> [' + s.n + "] ");
          a.appendChild(document.createTextNode(s.title + " · " + s.label));
          a.href = s.url;
          src.appendChild(a);
        });
        box.appendChild(src);
      }
      body.appendChild(box);
      scroll();
    }

    function send(text) {
      text = (text || "").trim();
      if (!text || busy) return;
      busy = true; button.disabled = true;
      addUser(text);
      var typing = el("div", "msg assistant typing", "<span></span><span></span><span></span>");
      body.appendChild(typing); scroll();
      var data = new FormData(form);
      data.set("message", text);
      fetch(form.action, { method: "POST", body: data, credentials: "same-origin", headers: { "X-CSRFToken": S.csrf, "X-Requested-With": "XMLHttpRequest" } })
        .then(function (r) { return r.json().catch(function () { return { ok: false }; }); })
        .then(function (json) {
          typing.remove();
          if (json.conversation) {
            convField.value = json.conversation;
            chat.setAttribute("data-conversation", json.conversation);
          }
          if (!json.ok) { addAssistant(json.error || chat.getAttribute("data-error"), true); return; }
          addAssistant(json.message, false);
          if (title && json.title) title.textContent = json.title;
          if (quota && json.quota_left != null) quota.textContent = quota.textContent.replace(/\d+/, json.quota_left);
          if (!chat.closest("[data-drawer]") && json.url && history.replaceState) history.replaceState(null, "", json.url);
        })
        .catch(function () { typing.remove(); addAssistant(chat.getAttribute("data-error"), true); })
        .then(function () { busy = false; button.disabled = false; input.focus(); });
    }

    form.addEventListener("submit", function (e) { e.preventDefault(); var t = input.value; input.value = ""; send(t); });
    input.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event("submit")); }
    });
    chat.querySelectorAll("[data-ask]").forEach(function (b) {
      b.addEventListener("click", function () { send(b.getAttribute("data-ask")); });
    });
  }

  document.querySelectorAll("[data-chat]").forEach(initChat);

  // Tiroir de l'assistant dans la page d'un cours
  var drawer = document.querySelector("[data-drawer]"), backdrop = document.querySelector("[data-drawer-backdrop]");
  if (drawer) {
    var open = function () {
      drawer.classList.add("open"); drawer.setAttribute("aria-hidden", "false"); backdrop.hidden = false;
      var t = drawer.querySelector("textarea"); if (t) setTimeout(function () { t.focus(); }, 200);
    };
    var close = function () { drawer.classList.remove("open"); drawer.setAttribute("aria-hidden", "true"); backdrop.hidden = true; };
    document.querySelectorAll("[data-open-drawer]").forEach(function (b) { b.addEventListener("click", open); });
    drawer.querySelectorAll("[data-close-drawer]").forEach(function (b) { b.addEventListener("click", close); });
    backdrop.addEventListener("click", close);
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
    // Les liens de source vers le cours courant font défiler le lecteur au lieu de recharger la page.
    drawer.addEventListener("click", function (e) {
      var a = e.target.closest("a[href]");
      if (!a || !window.savoirReaderGoto) return;
      var url = new URL(a.href, location.href);
      if (url.pathname === location.pathname && url.searchParams.get("page")) {
        e.preventDefault(); close(); window.savoirReaderGoto(parseInt(url.searchParams.get("page"), 10));
      }
    });
  }
})();
