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

  // Launch-list forms: prototype only, nothing is sent anywhere.
  [].slice.call(document.querySelectorAll("form[data-proto]")).forEach(function (f) {
    f.addEventListener("submit", function (e) { e.preventDefault(); f.closest(".signup").classList.add("sent"); });
  });
})();
