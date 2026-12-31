/* Shows the lesson questions one at a time. The questions are read from the
   list already in the page. Nothing is stored: a reload starts again. */
(function () {
  "use strict";
  var host = document.getElementById("practice");
  var list = document.getElementById("practice-list");
  if (!host || !list) { return; }

  var all = [];
  var tracks = [];
  Array.prototype.forEach.call(list.querySelectorAll("section"), function (s) {
    var track = s.getAttribute("data-track");
    if (tracks.indexOf(track) < 0) { tracks.push(track); }
    Array.prototype.forEach.call(s.querySelectorAll(":scope > ol > li"), function (li) {
      all.push({ track: track, url: s.getAttribute("data-url"), title: s.getAttribute("data-title"),
        q: li.querySelector(".q"), a: li.querySelector(".a") });
    });
  });

  var track = "";
  var queue = [];
  var total = 0;

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  function make(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) { n.className = cls; }
    if (text) { n.textContent = text; }
    return n;
  }

  function button(text, primary, run) {
    var b = make("button", "tool" + (primary ? " primary" : ""), text);
    b.type = "button";
    b.addEventListener("click", run);
    return b;
  }

  var bar = make("div", "filters");
  var group = make("div", "filter-group");
  group.setAttribute("role", "group");
  group.setAttribute("aria-label", "Course");
  [""].concat(tracks).forEach(function (t) {
    var c = make("button", "chip", t || "All lessons");
    c.type = "button";
    c.setAttribute("aria-pressed", t === "" ? "true" : "false");
    c.addEventListener("click", function () {
      track = t;
      Array.prototype.forEach.call(group.children, function (o) { o.setAttribute("aria-pressed", o === c ? "true" : "false"); });
      start(false);
    });
    group.appendChild(c);
  });
  bar.appendChild(group);
  var count = make("p", "filter-count");
  count.setAttribute("role", "status");
  var card = make("div", "practice-card");
  host.appendChild(bar);
  host.appendChild(count);
  host.appendChild(card);

  function start(focus) {
    queue = shuffle(all.filter(function (x) { return !track || x.track === track; }));
    total = queue.length;
    show(focus);
  }

  function show(focus) {
    card.textContent = "";
    var actions = make("div", "practice-actions");
    var first;
    if (!queue.length) {
      count.textContent = "All " + total + " questions done.";
      card.appendChild(make("div", "practice-q", "That was every question."));
      first = button("Start again", true, function () { start(true); });
      actions.appendChild(first);
      card.appendChild(actions);
      if (focus) { first.focus(); }
      return;
    }
    var item = queue[0];
    count.textContent = queue.length + (queue.length === 1 ? " question" : " questions") + " left.";
    var from = make("p", "from", "From ");
    var link = make("a", "", item.title);
    link.href = item.url;
    from.appendChild(link);
    card.appendChild(from);
    var q = make("div", "practice-q");
    q.appendChild(item.q.cloneNode(true));
    q.setAttribute("tabindex", "-1");
    card.appendChild(q);
    first = button("Show the answer", true, function () {
      var a = make("div", "practice-a");
      a.appendChild(item.a.cloneNode(true));
      card.insertBefore(a, actions);
      actions.textContent = "";
      var next = button("Next question", true, function () { queue.shift(); show(true); });
      actions.appendChild(next);
      actions.appendChild(button("Ask me again", false, function () { queue.push(queue.shift()); show(true); }));
      next.focus();
    });
    actions.appendChild(first);
    card.appendChild(actions);
    if (focus) { q.focus(); }
  }

  list.hidden = true;
  host.hidden = false;
  start(false);
})();
