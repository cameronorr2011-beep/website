/* FizzArcade player: click-to-play GameMonetize iframe, fullscreen, restart,
   share, favorite and "recently played". The iframe is created only after
   the visitor presses Play, so no game or ad code loads on page view. */
(function () {
  'use strict';

  function boot() {
    var data = document.getElementById('game-data');
    var stage = document.getElementById('stage');
    var playBtn = document.getElementById('playBtn');
    if (!data || !stage || !playBtn) return;

    var game;
    try { game = JSON.parse(data.textContent); } catch (error) { return; }
    var wrap = document.getElementById('playerWrap');
    var bar = document.getElementById('playerBar');
    var fullscreenBtn = document.querySelector('[data-fullscreen]');
    var restartBtn = document.querySelector('[data-restart]');
    var errorBox = document.getElementById('stageError');
    var started = false;
    var loadTimer = null;
    var loadingEl = null;

    function FZ() { return window.FizzArcade || null; }

    function setLoading(on) {
      if (on) {
        if (!loadingEl) {
          loadingEl = document.createElement('div');
          loadingEl.className = 'stage__loading';
          loadingEl.setAttribute('role', 'status');
          loadingEl.innerHTML = '<span class="spinner" aria-hidden="true"></span><span>Loading ' + (game.title || 'game').replace(/[<>&]/g, '') + '...</span>';
          stage.appendChild(loadingEl);
        }
        loadingEl.hidden = false;
      } else if (loadingEl) {
        loadingEl.hidden = true;
      }
    }

    function start() {
      if (started) return;
      started = true;
      if (errorBox) errorBox.hidden = true;
      var shade = document.getElementById('stageShade');
      if (shade) shade.remove();
      setLoading(true);

      var frame = document.createElement('iframe');
      frame.src = game.url;
      frame.title = game.title + ' game';
      // Send the page origin to GameMonetize on https so the play is attributed
      // to orrbiologicals.com. Nothing on this site blocks the referrer.
      frame.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
      frame.setAttribute('allow', 'autoplay; fullscreen; gamepad; accelerometer; gyroscope');
      frame.setAttribute('allowfullscreen', '');
      frame.setAttribute('scrolling', 'no');
      frame.addEventListener('load', function () {
        window.clearTimeout(loadTimer);
        setLoading(false);
      });
      stage.appendChild(frame);
      loadTimer = window.setTimeout(function () {
        if (loadingEl && !loadingEl.hidden) {
          if (errorBox) {
            errorBox.hidden = false;
            errorBox.innerHTML = 'The game is taking longer than usual to load. Check your connection, press <strong>Restart</strong>, or <a href="' + game.url + '" target="_blank" rel="noopener nofollow">open it in a new tab</a>.';
          }
        }
      }, 15000);

      if (restartBtn) restartBtn.disabled = false;
      if (FZ()) FZ().addRecent(game.slug);
    }

    playBtn.addEventListener('click', start);

    if (restartBtn) {
      restartBtn.addEventListener('click', function () {
        if (!started) { start(); return; }
        var frame = stage.querySelector('iframe');
        if (!frame) { start(); return; }
        setLoading(true);
        if (errorBox) errorBox.hidden = true;
        frame.src = game.url + (game.url.indexOf('?') === -1 ? '?' : '&') + 'r=' + Date.now();
        window.clearTimeout(loadTimer);
        loadTimer = window.setTimeout(function () { setLoading(false); }, 15000);
        if (FZ()) FZ().toast('Game restarted.');
      });
    }

    function fsElement() {
      return document.fullscreenElement || document.webkitFullscreenElement || document.msFullscreenElement;
    }
    function updateFsLabel() {
      if (!fullscreenBtn) return;
      var on = fsElement() === wrap;
      var label = fullscreenBtn.querySelector('[data-fs-text]');
      if (label) label.textContent = on ? 'Exit fullscreen' : 'Fullscreen';
      fullscreenBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
    }
    if (fullscreenBtn) {
      var canFs = !!(wrap.requestFullscreen || wrap.webkitRequestFullscreen || wrap.msRequestFullscreen);
      if (!canFs) {
        fullscreenBtn.addEventListener('click', function () {
          if (FZ()) FZ().toast('Fullscreen is not available in this browser. Use New tab instead.');
        });
      } else {
        fullscreenBtn.addEventListener('click', function () {
          if (fsElement() === wrap) {
            (document.exitFullscreen || document.webkitExitFullscreen || document.msExitFullscreen || function () {}).call(document);
          } else {
            (wrap.requestFullscreen || wrap.webkitRequestFullscreen || wrap.msRequestFullscreen).call(wrap).catch(function () {
              if (FZ()) FZ().toast('Fullscreen was blocked by the browser. Try New tab.');
            });
          }
        });
        document.addEventListener('fullscreenchange', updateFsLabel);
        document.addEventListener('webkitfullscreenchange', updateFsLabel);
      }
    }

    // Favorites button on the player bar.
    var favBtn = document.querySelector('[data-fav][data-fav-label]');
    if (favBtn && FZ()) {
      favBtn.setAttribute('aria-pressed', FZ().isFavorite(game.slug) ? 'true' : 'false');
      var text = favBtn.querySelector('[data-fav-text]');
      if (text) text.textContent = FZ().isFavorite(game.slug) ? 'Saved' : 'Favorite';
      window.addEventListener('fizz:change', function () {
        var saved = FZ().isFavorite(game.slug);
        favBtn.setAttribute('aria-pressed', saved ? 'true' : 'false');
        var label = favBtn.querySelector('[data-fav-text]');
        if (label) label.textContent = saved ? 'Saved' : 'Favorite';
      });
    }

    // Share button: native share sheet when available, otherwise copy the link.
    var shareBtn = document.querySelector('[data-share]');
    if (shareBtn) {
      shareBtn.addEventListener('click', function () {
        var url = window.location.href.split('#')[0];
        var title = game.title + ' - FizzArcade';
        if (navigator.share) {
          navigator.share({ title: title, url: url }).catch(function () { /* dismissed */ });
          return;
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(url).then(function () {
            if (FZ()) FZ().toast('Link copied.');
          }).catch(function () {
            if (FZ()) FZ().toast('Could not copy the link. Copy it from the address bar.');
          });
        } else if (FZ()) {
          FZ().toast('Copy the link from the address bar to share.');
        }
      });
    }

    // Press Enter on the play overlay also starts (it is a real button, so
    // this is native). Keep a reference so unused warnings do not fire.
    void bar;
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
