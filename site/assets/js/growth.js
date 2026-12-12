// TS-WEB-GROWTH-001 page behaviour. No tracking, no network calls, no cookies.
(function () {
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Mobile menu
  var mb = document.querySelector(".menu-btn"), sheet = document.querySelector(".sheet");
  if (mb && sheet) mb.addEventListener("click", function () {
    var open = sheet.classList.toggle("open");
    mb.setAttribute("aria-expanded", open);
  });

  // Review notes on/off (prototype only)
  var nb = document.getElementById("notes-toggle");
  if (nb) nb.addEventListener("click", function () {
    var clean = document.body.classList.toggle("clean");
    nb.textContent = clean ? "Show review notes" : "Hide review notes";
  });

  // Hero: the message thread. Each stage shows a real app screenshot.
  var thread = document.querySelector("[data-thread]");
  if (thread) {
    var btns = [].slice.call(thread.querySelectorAll("button"));
    var img = document.getElementById("stage-img"), box = document.getElementById("stagebox");
    var who = document.getElementById("said-who"), txt = document.getElementById("said-txt");
    var i = 0, timer = null, touched = false;
    function show(n, user) {
      i = n;
      btns.forEach(function (b, k) { b.setAttribute("aria-selected", k === n); });
      var b = btns[n];
      box.style.setProperty("--k", b.dataset.c);
      img.src = b.dataset.img; img.alt = b.dataset.alt;
      who.textContent = b.dataset.who; txt.textContent = b.dataset.txt;
      if (user) { touched = true; clearInterval(timer); b.scrollIntoView({ inline: "nearest", block: "nearest" }); }
    }
    btns.forEach(function (b, k) {
      b.addEventListener("click", function () { show(k, true); });
      b.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight") { e.preventDefault(); btns[(k + 1) % btns.length].focus(); show((k + 1) % btns.length, true); }
        if (e.key === "ArrowLeft") { e.preventDefault(); btns[(k + btns.length - 1) % btns.length].focus(); show((k + btns.length - 1) % btns.length, true); }
      });
    });
    show(+(thread.dataset.start || 0));
    if (!reduce) timer = setInterval(function () { if (!touched) show((i + 1) % btns.length); }, 3600);
  }

  // Studios switcher
  var tabs = [].slice.call(document.querySelectorAll(".tab[data-pane]"));
  tabs.forEach(function (t) {
    t.addEventListener("click", function () {
      tabs.forEach(function (o) {
        var on = o === t; o.setAttribute("aria-selected", on);
        document.getElementById(o.dataset.pane).hidden = !on;
      });
    });
  });

  // Two looks toggle
  var ld = document.getElementById("look-dark"), ll = document.getElementById("look-light"), li = document.getElementById("look-img");
  function look(light) {
    li.src = "/assets/img/g1/mac-home-home-" + (light ? "light" : "dark") + ".webp";
    li.alt = "Mac home in the " + (light ? "Light Sand" : "Dark Forest") + " look";
    ld.className = "btn btn-sm " + (light ? "btn-quiet" : "btn-primary"); ll.className = "btn btn-sm " + (light ? "btn-primary" : "btn-quiet");
    ld.setAttribute("aria-pressed", !light); ll.setAttribute("aria-pressed", light);
  }
  if (ld && ll) { ld.addEventListener("click", function () { look(false); }); ll.addEventListener("click", function () { look(true); }); }

  // Launch-list forms: sent to Netlify Forms (form name "launch-list"). Without JavaScript the form still posts normally.
  [].slice.call(document.querySelectorAll("form[data-launch]")).forEach(function (f) {
    var box = f.closest(".signup"), msg = f.querySelector(".ok"), btn = f.querySelector("button[type=submit]");
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      if (f.querySelector("[name=bot-field]").value) return;
      var body = [].slice.call(f.querySelectorAll("input[name]")).map(function (i) { return encodeURIComponent(i.name) + "=" + encodeURIComponent(i.value); }).join("&");
      btn.disabled = true; box.classList.remove("sent", "err");
      fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: body }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        msg.textContent = "You're on the list. We'll email you the day it opens on the App Store.";
        box.classList.add("sent"); f.querySelector("input[type=email]").value = "";
      }).catch(function () {
        msg.textContent = "That didn't go through. Please try again in a moment.";
        box.classList.add("sent", "err");
      }).then(function () { btn.disabled = false; });
    });
  });
})();

// Tappable app demos: every screen is a real capture; tap areas, tabs and Back move between them.
(function () {
  document.querySelectorAll("[data-ad]").forEach(function (ad) {
    var screens = {}, stack = [], cur = null;
    ad.querySelectorAll(".ad-s").forEach(function (s) { screens[s.getAttribute("data-id")] = s; });
    var name = ad.querySelector(".ad-name"), chip = ad.querySelector(".ad-chip"), hint = ad.querySelector(".ad-hint");
    var lookBtn = ad.querySelector(".ad-look"), hintBtn = ad.querySelector(".ad-hints"), tabs = ad.querySelectorAll(".ad-tabs button");
    function look() { return ad.getAttribute("data-look"); }
    function load(s) { var i = s.querySelector("img"), u = i.getAttribute("data-base") + look() + ".webp"; if (i.getAttribute("src") !== u) i.setAttribute("src", u); }
    function warm(s) { s.querySelectorAll(".ad-tap").forEach(function (t) { var n = screens[t.getAttribute("data-go")]; if (n) { var im = new Image(); im.src = n.querySelector("img").getAttribute("data-base") + look() + ".webp"; } }); }
    function show(id, push, focus) {
      var s = screens[id]; if (!s || s === cur) return;
      if (cur) { if (push) stack.push(cur.getAttribute("data-id")); cur.hidden = true; }
      load(s); s.hidden = false; cur = s;
      name.textContent = s.getAttribute("data-name");
      chip.textContent = s.getAttribute("data-status"); chip.className = "chip-st ad-chip " + s.getAttribute("data-st");
      hint.textContent = s.getAttribute("data-hint");
      tabs.forEach(function (t) { var g = t.getAttribute("data-go"); t.setAttribute("aria-pressed", id === g || id.replace(/\d+$/, "") === g ? "true" : "false"); });
      warm(s);
      if (focus) { var f = s.querySelector(".ad-tap"); if (f) f.focus({ preventScroll: true }); }
    }
    function go(target, viaTap) {
      if (target === "back") { var p = stack.pop(); if (p) { var c = cur; show(p, false, viaTap); } else if (cur.getAttribute("data-id") !== "home") show("home", false, viaTap); return; }
      if (target === "home" && !viaTap) stack = [];
      show(target, true, viaTap);
    }
    ad.addEventListener("click", function (e) {
      var b = e.target.closest("[data-go]"); if (!b || !ad.contains(b)) return;
      go(b.getAttribute("data-go"), b.classList.contains("ad-tap"));
    });
    lookBtn.addEventListener("click", function () {
      var light = look() !== "light"; ad.setAttribute("data-look", light ? "light" : "dark");
      lookBtn.setAttribute("aria-pressed", light ? "true" : "false"); load(cur); warm(cur);
    });
    hintBtn.addEventListener("click", function () {
      var on = ad.getAttribute("data-hints") !== "on"; ad.setAttribute("data-hints", on ? "on" : "off"); hintBtn.setAttribute("aria-pressed", on ? "true" : "false");
    });
    ad.setAttribute("data-hints", "on");
    var first = ad.querySelector(".ad-s"), start = ad.getAttribute("data-start"); cur = null; first.hidden = true;
    if (start && screens[start] && start !== "home") stack.push("home");
    show(start && screens[start] ? start : first.getAttribute("data-id"), false, false);
  });
})();
