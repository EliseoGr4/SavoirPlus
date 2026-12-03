/* Savoir+ — comportements communs (sans dépendance). */
(function () {
  "use strict";
  var S = window.SAVOIR || {};
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  function post(url, data) {
    var body = data instanceof FormData ? data : new URLSearchParams(data || {});
    return fetch(url, {
      method: "POST", body: body, credentials: "same-origin",
      headers: { "X-CSRFToken": S.csrf, "X-Requested-With": "XMLHttpRequest" }
    });
  }
  window.savoirPost = post;

  // --- Thème clair / sombre ---------------------------------------------------
  $$("[data-theme-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      try { localStorage.setItem("savoir-theme", next); } catch (e) {}
    });
  });

  // --- Sélecteurs soumis automatiquement (langue, filtres) ----------------------
  $$("select[data-autosubmit]").forEach(function (sel) {
    sel.addEventListener("change", function () { sel.form.submit(); });
  });

  // --- Menus déroulants -----------------------------------------------------------
  $$("[data-dropdown]").forEach(function (btn) {
    var panel = $(btn.getAttribute("data-dropdown"));
    if (!panel) return;
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      panel.hidden = !panel.hidden;
      btn.setAttribute("aria-expanded", String(!panel.hidden));
    });
    document.addEventListener("click", function (e) {
      if (!panel.hidden && !panel.contains(e.target)) { panel.hidden = true; btn.setAttribute("aria-expanded", "false"); }
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") { panel.hidden = true; btn.setAttribute("aria-expanded", "false"); } });
  });

  // --- Barre latérale (mobile) ------------------------------------------------------
  var sidebar = $("#sidebar"), backdrop = $("#sidebar-backdrop");
  function closeSidebar() { if (sidebar) sidebar.classList.remove("open"); if (backdrop) backdrop.hidden = true; }
  $$("[data-sidebar-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () { sidebar.classList.add("open"); backdrop.hidden = false; });
  });
  if (backdrop) backdrop.addEventListener("click", closeSidebar);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeSidebar(); });

  // --- Afficher / masquer le mot de passe -------------------------------------------
  $$("[data-password-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = btn.parentNode.querySelector("input");
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-' + (show ? "eye-off" : "eye") + '"></use></svg>';
    });
  });

  // --- Confirmation avant action sensible : <button data-confirm="Message"> ------------
  document.addEventListener("click", function (e) {
    var el = e.target.closest("[data-confirm]");
    if (el && !window.confirm(el.getAttribute("data-confirm"))) e.preventDefault();
  });

  // --- Affichage / masquage : <button data-toggle=".extra"> ------------------------------
  $$("[data-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var targets = $$(btn.getAttribute("data-toggle"));
      var show = targets.length && targets[0].hidden;
      targets.forEach(function (t) { t.hidden = !show; });
      var label = btn.querySelector("[data-label]") || btn;
      if (btn.getAttribute("data-label-hide")) label.textContent = show ? btn.getAttribute("data-label-hide") : btn.getAttribute("data-label-show");
    });
  });

  // --- Zones de dépôt de fichiers (glisser-déposer) ----------------------------------------
  $$(".dropzone").forEach(function (zone) {
    var input = zone.querySelector("input[type=file]"), out = zone.querySelector("[data-file-name]");
    if (!input) return;
    var show = function () {
      if (input.files && input.files.length) {
        var f = input.files[0];
        if (out) out.textContent = f.name + " · " + Math.max(1, Math.round(f.size / 1024)) + " Ko";
        zone.classList.add("has-file");
      }
    };
    ["dragenter", "dragover"].forEach(function (ev) { zone.addEventListener(ev, function (e) { e.preventDefault(); zone.classList.add("drag"); }); });
    ["dragleave", "drop"].forEach(function (ev) { zone.addEventListener(ev, function () { zone.classList.remove("drag"); }); });
    zone.addEventListener("drop", function (e) {
      e.preventDefault();
      if (e.dataTransfer && e.dataTransfer.files.length) { input.files = e.dataTransfer.files; show(); }
    });
    input.addEventListener("change", show);
  });

  // --- Formulaires en cascade : la liste suit le parent choisi --------------------------------
  function cascade(parentSel, childSel, mapName) {
    var parent = $(parentSel), child = $(childSel), map = window[mapName];
    if (!parent || !child || !map) return;
    var all = $$("option", child).map(function (o) { return { value: o.value, text: o.text }; });
    var selected = child.value;
    var refresh = function () {
      child.innerHTML = "";
      all.forEach(function (o) {
        if (o.value === "" || !parent.value || String(map[o.value]) === parent.value) {
          var opt = new Option(o.text, o.value); if (o.value === selected) opt.selected = true; child.add(opt);
        }
      });
    };
    parent.addEventListener("change", function () { selected = ""; refresh(); });
    refresh();
  }
  cascade("#id_domain", "#id_subject", "SUBJECT_DOMAINS");

  // --- Quiz : enregistrement automatique de chaque réponse --------------------------------------
  var quiz = $("#quiz-form");
  if (quiz) {
    var flag = $("#saved-flag"), counter = $("[data-answered]"), remaining = $("[data-remaining]"), meter = $("#quiz-meter");
    $$(".choice input[type=radio]", quiz).forEach(function (input) {
      input.addEventListener("change", function () {
        var data = new FormData();
        data.append("current", quiz.querySelector("[name=current]").value);
        data.append("choice", input.value);
        data.append("autosave", "1");
        if (flag) { flag.classList.remove("show"); }
        post(quiz.action || location.href, data).then(function (r) { return r.json(); }).then(function (json) {
          if (!json.ok) return;
          if (flag) flag.classList.add("show");
          if (counter) counter.textContent = json.answered;
          if (remaining) {
            remaining.textContent = json.remaining;
            var box = remaining.closest("[data-remaining-box]"); if (box) box.hidden = json.remaining === 0;
          }
          if (meter) meter.style.width = json.percent + "%";
          var current = $(".qnav button.current"); if (current) current.setAttribute("data-answered", "1");
        }).catch(function () { /* hors ligne : la réponse sera envoyée avec la navigation */ });
      });
    });
    // Modale de soumission : rappel des questions sans réponse (confirmation native du navigateur).
    $$("[data-submit-quiz]").forEach(function (submit) {
      submit.addEventListener("click", function (e) {
        var left = remaining ? parseInt(remaining.textContent, 10) || 0 : 0;
        var msg = left ? submit.getAttribute("data-confirm-left").replace("%n", left) : submit.getAttribute("data-confirm-ok");
        if (!window.confirm(msg)) e.preventDefault();
      });
    });
    // Chronomètre optionnel
    var timer = $("[data-deadline]");
    if (timer) {
      var deadline = new Date(timer.getAttribute("data-deadline")).getTime(), out = timer.querySelector("span");
      var tick = function () {
        var left = Math.max(0, Math.floor((deadline - Date.now()) / 1000));
        var m = Math.floor(left / 60), s = left % 60;
        out.textContent = m + ":" + (s < 10 ? "0" : "") + s;
        timer.classList.toggle("low", left <= 60);
        if (left <= 0) {
          clearInterval(handle);
          var f = document.createElement("input"); f.type = "hidden"; f.name = "submit"; f.value = "1"; quiz.appendChild(f);
          var t = document.createElement("input"); t.type = "hidden"; t.name = "timeout"; t.value = "1"; quiz.appendChild(t);
          quiz.submit();
        }
      };
      var handle = setInterval(tick, 1000); tick();
    }
  }

  // --- Application installable et lecture hors ligne ----------------------------------------------
  if ("serviceWorker" in navigator && S.sw) {
    window.addEventListener("load", function () { navigator.serviceWorker.register(S.sw, { scope: "/" }).catch(function () {}); });
  }
  var banner = $("#offline-banner");
  function online() { if (banner) banner.hidden = navigator.onLine; }
  window.addEventListener("online", online); window.addEventListener("offline", online); online();

  function savedCourses() { try { return JSON.parse(localStorage.getItem("savoir-offline") || "{}"); } catch (e) { return {}; } }
  function storeSaved(map) { try { localStorage.setItem("savoir-offline", JSON.stringify(map)); } catch (e) {} }
  $$("[data-offline-save]").forEach(function (btn) {
    var id = btn.getAttribute("data-course"), urls = JSON.parse(btn.getAttribute("data-urls")), label = btn.querySelector("span");
    var render = function () {
      var saved = !!savedCourses()[id];
      label.textContent = saved ? btn.getAttribute("data-label-saved") : btn.getAttribute("data-label-save");
      btn.classList.toggle("soft", saved);
    };
    if (!("caches" in window)) { btn.hidden = true; return; }
    render();
    btn.addEventListener("click", function () {
      var map = savedCourses();
      caches.open("savoir-offline").then(function (cache) {
        if (map[id]) {
          return Promise.all(urls.map(function (u) { return cache.delete(u, { ignoreSearch: true }); })).then(function () { delete map[id]; });
        }
        label.textContent = "…";
        return cache.addAll(urls).then(function () { map[id] = { title: btn.getAttribute("data-title"), url: urls[0], at: Date.now() }; });
      }).then(function () { storeSaved(map); render(); }).catch(function () { render(); });
    });
  });
  var list = $("#offline-list");
  if (list) {
    var map = savedCourses();
    Object.keys(map).forEach(function (id) {
      var a = document.createElement("a"); a.className = "btn block"; a.href = map[id].url; a.textContent = map[id].title; list.appendChild(a);
    });
  }
  // Déconnexion : on efface les cours enregistrés sur cet appareil (confidentialité).
  $$("form[action$='/deconnexion/']").forEach(function (f) {
    f.addEventListener("submit", function () {
      try { localStorage.removeItem("savoir-offline"); if ("caches" in window) caches.delete("savoir-offline"); } catch (e) {}
    });
  });
})();
