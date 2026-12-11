/* Orr Biologicals — cookie and storage choice.
 *
 * Load this synchronously in <head>, before any other script. The build step
 * tools/site/apply_consent.py puts it there on every public page.
 *
 * Behaviour:
 *   - Before Accept, only the shop (cart and checkout) and this choice may
 *     use browser storage. Every other localStorage / sessionStorage key is
 *     invisible and cannot be written. That covers the game, the Digital Lab,
 *     the literature cache and any future script, including minified bundles.
 *   - Accept and Reject are one click each, equal weight, on the first layer.
 *   - Ignoring the bar is Reject: no record is written and nothing optional
 *     runs. A choice is remembered for 365 days.
 *   - The footer [data-cookie-settings] link opens the bar again.
 *   - The PhycoLens iframe waits for Accept (see phycolens.html).
 *
 * This file makes no network calls and sets no cookies.
 */
(function () {
  "use strict";
  if (window.OBConsent) return;

  var KEY = "ob-cookie-consent";
  var VERSION = "2";
  var YEAR = 365 * 24 * 60 * 60 * 1000;
  var script = document.currentScript;
  var privacyHref = (script && script.getAttribute("data-privacy")) || "/privacy#cookies";
  var SHOP_KEYS = {
    "ob-cookie-consent": true,
    "orr-cart": true,
    "orr-biologicals-store-v1": true
  };
  var waiting = [];
  var bannerEl = null;
  var lastFocus = null;
  var state = readChoice();

  function now() {
    return Date.now();
  }

  function readChoice() {
    try {
      var raw = window.localStorage.getItem(KEY);
      if (!raw) return null;
      var record = JSON.parse(raw);
      if (!record || typeof record !== "object") return null;
      var stamp = parseInt(record.t, 10);
      if (!stamp || stamp > now() || now() - stamp > YEAR) return null;
      if (record.v === VERSION) {
        return record.choice === "accept" || record.choice === "reject" ? record.choice : null;
      }
      /* One-time migration from the 2026 "all / essential" banner. It was an
         explicit choice, so it carries over rather than asking twice. */
      if (record.v === 1 || record.v === "1") {
        if (record.choice === "all") return "accept";
        if (record.choice === "essential") return "reject";
      }
      return null;
    } catch (error) {
      return null;
    }
  }

  function remember(choice) {
    try {
      var stamp = now();
      window.localStorage.setItem(KEY, JSON.stringify({
        v: VERSION,
        choice: choice,
        t: stamp,
        exp: stamp + YEAR
      }));
    } catch (error) { /* the choice still holds for this page */ }
  }

  function shopKey(key) {
    return Object.prototype.hasOwnProperty.call(SHOP_KEYS, String(key));
  }

  function storageAllowed(key) {
    return state === "accept" || shopKey(key);
  }

  /* Patch the Storage prototype, not one module. This is what keeps a new or
     minified script from writing a preference before the visitor chooses. */
  function guardStorage() {
    try {
      var proto = window.Storage && window.Storage.prototype;
      if (!proto || proto.__obConsentGuard) return;
      var getItem = proto.getItem;
      var setItem = proto.setItem;
      proto.getItem = function (key) {
        return storageAllowed(key) ? getItem.call(this, key) : null;
      };
      proto.setItem = function (key, value) {
        if (!storageAllowed(key)) return;
        return setItem.call(this, key, value);
      };
      proto.__obConsentGuard = true;
    } catch (error) { /* storage still behaves normally on very old browsers */ }
  }

  function clearStore(store) {
    try {
      var keys = [];
      for (var i = 0; i < store.length; i += 1) keys.push(store.key(i));
      for (var j = 0; j < keys.length; j += 1) {
        if (!shopKey(keys[j])) store.removeItem(keys[j]);
      }
    } catch (error) {}
  }

  function clearOptional() {
    clearStore(window.localStorage);
    clearStore(window.sessionStorage);
  }

  function whenGranted(callback) {
    if (typeof callback !== "function") return;
    if (state === "accept") callback();
    else waiting.push(callback);
  }

  function runWaiting() {
    var queued = waiting;
    waiting = [];
    for (var i = 0; i < queued.length; i += 1) {
      try { queued[i](); } catch (error) {}
    }
  }

  /* Future opt-in scripts can be marked:
       <script type="text/plain" data-consent="analytics" src="..."></script>
     and iframes can be marked:
       <iframe data-consent-src="https://..."></iframe>
     Neither is fetched until Accept. */
  function activateGated() {
    var scripts = document.querySelectorAll('script[type="text/plain"][data-consent]');
    for (var i = 0; i < scripts.length; i += 1) {
      var old = scripts[i];
      if (old.getAttribute("data-ob-active") === "true") continue;
      var next = document.createElement("script");
      for (var a = 0; a < old.attributes.length; a += 1) {
        var name = old.attributes[a].name;
        if (name === "type" || name === "data-consent" || name === "data-src") continue;
        next.setAttribute(name, old.attributes[a].value);
      }
      var source = old.getAttribute("data-src") || old.getAttribute("src");
      if (source) next.src = source;
      else next.text = old.text;
      next.async = false;
      old.setAttribute("data-ob-active", "true");
      (document.head || document.documentElement).appendChild(next);
    }
    var frames = document.querySelectorAll("[data-consent-src]");
    for (var f = 0; f < frames.length; f += 1) {
      var frame = frames[f];
      var src = frame.getAttribute("data-consent-src");
      if (src) {
        frame.setAttribute("src", src);
        frame.removeAttribute("data-consent-src");
      }
    }
  }

  function dispatch(choice) {
    try {
      window.dispatchEvent(new CustomEvent("ob-consent", { detail: { choice: choice } }));
    } catch (error) {
      var event = document.createEvent("CustomEvent");
      event.initCustomEvent("ob-consent", true, true, { choice: choice });
      window.dispatchEvent(event);
    }
  }

  function decide(choice) {
    remember(choice);
    state = choice;
    if (choice === "accept") {
      runWaiting();
      activateGated();
    } else {
      clearOptional();
    }
    closeBanner(true);
    dispatch(choice);
  }

  function closeBanner(restore) {
    var el = bannerEl;
    bannerEl = null;
    if (el && el.parentNode) el.parentNode.removeChild(el);
    if (restore && lastFocus && typeof lastFocus.focus === "function") lastFocus.focus();
    lastFocus = null;
  }

  function updateState() {
    if (!bannerEl) return;
    var current = bannerEl.querySelector(".ob-c-current");
    var close = bannerEl.querySelector(".ob-c-close");
    if (state) {
      if (current) {
        current.hidden = false;
        current.textContent = "Current choice: " + (state === "accept" ? "Accepted" : "Rejected") + ".";
      }
      if (close) close.hidden = false;
    } else {
      if (current) current.hidden = true;
      if (close) close.hidden = true;
    }
  }

  function showBanner() {
    if (!document.body) return;
    if (bannerEl && document.body.contains(bannerEl)) {
      bannerEl.hidden = false;
      bannerEl.focus();
      return;
    }
    var el = document.createElement("section");
    el.id = "ob-consent";
    el.setAttribute("role", "region");
    el.setAttribute("aria-labelledby", "ob-c-title");
    el.setAttribute("aria-describedby", "ob-c-text");
    el.setAttribute("tabindex", "-1");
    el.innerHTML =
      '<div class="ob-c-inner">' +
        '<h2 class="ob-c-sr" id="ob-c-title">Cookie choice</h2>' +
        '<p class="ob-c-text" id="ob-c-text"><strong>Cookies.</strong> Only your cart and your choice are kept. Nothing else runs without Accept. No answer means no. <a class="ob-c-privacy" href="#">Privacy</a>.</p>' +
        '<p class="ob-c-current" hidden></p>' +
        '<div class="ob-c-actions">' +
          '<button type="button" class="ob-c-btn ob-c-reject">Reject</button>' +
          '<button type="button" class="ob-c-btn ob-c-accept">Accept</button>' +
          '<button type="button" class="ob-c-close" hidden>Close</button>' +
        '</div>' +
      '</div>';
    var link = el.querySelector(".ob-c-privacy");
    if (link) link.href = privacyHref;
    var accept = el.querySelector(".ob-c-accept");
    var reject = el.querySelector(".ob-c-reject");
    var close = el.querySelector(".ob-c-close");
    if (accept) accept.addEventListener("click", function () { decide("accept"); });
    if (reject) reject.addEventListener("click", function () { decide("reject"); });
    if (close) close.addEventListener("click", function () { closeBanner(true); });
    bannerEl = el;
    document.body.insertBefore(el, document.body.firstChild);
    updateState();
    el.focus();
  }

  function openBanner() {
    if (!bannerEl) {
      lastFocus = document.activeElement;
      showBanner();
    } else {
      bannerEl.hidden = false;
      bannerEl.focus();
    }
  }

  function addFooterLink() {
    /* The store and the header cart both use <footer> inside a drawer. Pick the
       page footer, never the last <footer> in the document. */
    var footers = document.querySelectorAll("footer.site-foot, footer.science-footer");
    if (!footers.length) footers = document.getElementsByTagName("footer");
    if (!footers.length) footers = document.querySelectorAll('[role="contentinfo"]');
    if (!footers.length) return;
    var footer = footers[footers.length - 1];
    if (footer.querySelector("[data-cookie-settings]")) return;
    var link = document.createElement("a");
    link.href = privacyHref;
    link.setAttribute("data-cookie-settings", "");
    link.className = "ob-c-footlink";
    link.textContent = "Cookie settings";
    var legalNav = footer.querySelector('.footer-base nav[aria-label="Legal"]');
    if (legalNav) {
      legalNav.appendChild(link);
      return;
    }
    var legal = footer.querySelector(".foot-legal");
    if (legal) {
      var line = legal.querySelector("p:last-of-type");
      if (!line) {
        line = document.createElement("p");
        legal.appendChild(line);
      }
      line.appendChild(document.createTextNode(" · "));
      line.appendChild(link);
      return;
    }
    var paragraph = document.createElement("p");
    paragraph.className = "ob-c-footline";
    paragraph.appendChild(link);
    footer.appendChild(paragraph);
  }

  function injectStyles() {
    if (document.getElementById("ob-consent-style")) return;
    var style = document.createElement("style");
    style.id = "ob-consent-style";
    style.textContent = [
      "#ob-consent{position:fixed;left:0;right:0;bottom:0;z-index:70;display:flex;justify-content:center;padding:0 16px 8px;pointer-events:none;font-family:var(--font-sans,\"Questrial\",\"Helvetica Neue\",Arial,sans-serif);font-size:13px;line-height:1.5;color:#0B0B0B;text-align:left}",
      "#ob-consent .ob-c-inner{pointer-events:auto;display:flex;align-items:center;gap:18px;width:min(1040px,100%);padding:8px 16px;background:#FFFFFF;border:1px solid rgba(11,11,11,.18);border-radius:4px;box-shadow:0 12px 34px rgba(11,11,11,.16)}",
      "#ob-consent .ob-c-sr{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}",
      "#ob-consent .ob-c-text{margin:0;flex:1;min-width:0}",
      "#ob-consent .ob-c-text strong{font-weight:600}",
      "#ob-consent .ob-c-text a{color:inherit;text-decoration:underline;text-underline-offset:3px}",
      "#ob-consent .ob-c-current{margin:4px 0 0;font-size:12px;color:rgba(11,11,11,.62)}",
      "#ob-consent .ob-c-actions{display:flex;align-items:center;gap:8px;flex:none}",
      "#ob-consent .ob-c-btn{min-height:44px;min-width:92px;padding:0 16px;border:1px solid #0B0B0B;border-radius:4px;background:#0B0B0B;color:#FFFFFF;font:inherit;font-size:13px;font-weight:500;letter-spacing:.01em;cursor:pointer}",
      "#ob-consent .ob-c-btn:hover{background:#FFFFFF;color:#0B0B0B}",
      "#ob-consent .ob-c-btn:focus-visible{outline:2px solid #C9FF4A;outline-offset:2px}",
      "#ob-consent .ob-c-close{border:0;background:none;color:#0B0B0B;font:inherit;font-size:12px;text-decoration:underline;text-underline-offset:3px;padding:6px;cursor:pointer}",
      "#ob-consent .ob-c-close[hidden],#ob-consent .ob-c-current[hidden]{display:none}",
      "[data-cookie-settings]{cursor:pointer}",
      ".ob-c-footlink{text-decoration:underline;text-underline-offset:3px}",
      "@media(max-width:640px){#ob-consent{padding:0 8px calc(8px + env(safe-area-inset-bottom))}#ob-consent .ob-c-inner{display:block;padding:11px;max-height:45vh;overflow:auto}#ob-consent .ob-c-text{font-size:12.5px;line-height:1.4}#ob-consent .ob-c-actions{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}#ob-consent .ob-c-btn{width:100%;min-width:0;min-height:44px}#ob-consent .ob-c-close{grid-column:1/-1;min-height:32px;justify-self:center;margin-top:2px}}",
      "@media(prefers-reduced-motion:reduce){#ob-consent *{transition:none!important;animation:none!important}}",
      "@media print{#ob-consent{display:none!important}}"
    ].join("");
    (document.head || document.documentElement).appendChild(style);
  }

  function boot() {
    injectStyles();
    addFooterLink();
    if (state === "accept") {
      runWaiting();
      activateGated();
    }
    if (!state) showBanner();
  }

  document.addEventListener("click", function (event) {
    var node = event.target;
    while (node && node !== document) {
      if (node.nodeType === 1 && node.hasAttribute("data-cookie-settings")) {
        event.preventDefault();
        openBanner();
        return;
      }
      node = node.parentNode;
    }
  }, false);

  document.addEventListener("keydown", function (event) {
    if ((event.key === "Escape" || event.key === "Esc") && bannerEl) {
      if (state) closeBanner(true);
      else decide("reject");
    }
  }, false);

  window.OBConsent = {
    get: function () { return state || "reject"; },
    granted: function () { return state === "accept"; },
    ask: openBanner,
    reset: function () {
      try { window.localStorage.removeItem(KEY); } catch (error) {}
      state = null;
      openBanner();
    },
    whenGranted: whenGranted
  };

  guardStorage();

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
