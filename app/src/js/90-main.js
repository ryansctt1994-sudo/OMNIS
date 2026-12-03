/* Boot. */
(function () {
  "use strict";
  addEventListener("hashchange", LUX.route);
  LUX.route();
  document.documentElement.dataset.ready = "1";
})();
