// The Pulse promo's store badge for the reader's device (docs/design-system.md "House promo (Pulse)"). Runs in the
// head, before the page draws, and only marks <html data-store>; promo.css shows the matching badge, so nothing shifts.
// iPhone, iPad, iPod, and iPadOS (which reports itself as a Macintosh with a touch screen): the App Store. Android:
// Google Play. Anything else, or no script: both badges.
(function () {
  var u = navigator.userAgent, s = /iPhone|iPad|iPod/.test(u) || (/Macintosh/.test(u) && navigator.maxTouchPoints > 1) ? "ios" : /Android/.test(u) ? "android" : "";
  if (s) document.documentElement.setAttribute("data-store", s);
})();
