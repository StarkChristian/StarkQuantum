/* Filters a list by the data attributes on its entries. The full list is in
   the page, so without script everything is simply shown. */
(function () {
  "use strict";
  Array.prototype.forEach.call(document.querySelectorAll("[data-filter-for]"), function (bar) {
    var id = bar.getAttribute("data-filter-for");
    var list = document.getElementById(id);
    var count = document.getElementById(id + "-count");
    var chips = bar.querySelectorAll(".chip");
    var chosen = {};
    var keys = [];
    Array.prototype.forEach.call(chips, function (c) {
      var k = c.getAttribute("data-key");
      if (keys.indexOf(k) < 0) { keys.push(k); }
    });
    var items = list.querySelectorAll(keys.map(function (k) { return "li[data-" + k + "]"; }).join(","));

    function apply() {
      var shown = 0;
      Array.prototype.forEach.call(items, function (li) {
        var ok = keys.every(function (k) { return !chosen[k] || li.getAttribute("data-" + k) === chosen[k]; });
        li.hidden = !ok;
        if (ok) { shown++; }
      });
      Array.prototype.forEach.call(list.querySelectorAll("section"), function (s) {
        s.hidden = !s.querySelector("li:not([hidden])");
      });
      var noun = list.getAttribute("data-noun");
      count.textContent = shown
        ? "Showing " + shown + " of " + items.length + " " + noun + "s."
        : "No " + noun + " matches both filters. Set one of them back to All.";
    }

    Array.prototype.forEach.call(chips, function (chip) {
      chip.addEventListener("click", function () {
        var k = chip.getAttribute("data-key");
        chosen[k] = chip.getAttribute("data-value");
        Array.prototype.forEach.call(chips, function (c) {
          if (c.getAttribute("data-key") === k) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); }
        });
        apply();
      });
    });
    bar.hidden = false;
    apply();
  });
})();
