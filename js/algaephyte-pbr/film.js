// PBR-1 concept film: chapter seeking, active-chapter state and silent viewport playback.
// The film itself is a pre-rendered 24 s loop (Blender Cycles + Kaggle timeline); this module
// only drives the HTMLVideoElement. No network requests and no data leave the page.

export function initFilm() {
  const video = document.querySelector("[data-pbr-film]");
  const chapters = Array.from(document.querySelectorAll("[data-film-time]"));
  if (!video || !chapters.length) return;

  const starts = chapters.map((button) => Number(button.dataset.filmTime));
  const DURATION = 24;

  const setActive = (time) => {
    let active = 0;
    for (let i = 0; i < starts.length; i += 1) {
      if (Number.isFinite(starts[i]) && time + 0.03 >= starts[i]) active = i;
    }
    chapters.forEach((button, i) => button.setAttribute("aria-pressed", i === active ? "true" : "false"));
  };

  const safePlay = () => {
    const attempt = video.play();
    if (attempt && typeof attempt.catch === "function") attempt.catch(() => {});
  };

  const jumpTo = (seconds) => {
    setActive(seconds);
    const target = Math.min(seconds + 0.04, DURATION - 0.05);
    if (video.readyState >= 1) {
      video.currentTime = target;
      safePlay();
      return;
    }
    video.addEventListener("loadedmetadata", () => {
      video.currentTime = target;
      safePlay();
    }, { once: true });
    video.load();
  };

  chapters.forEach((button) => {
    button.addEventListener("click", () => jumpTo(Number(button.dataset.filmTime)));
  });
  video.addEventListener("timeupdate", () => setActive(video.currentTime));
  video.addEventListener("seeked", () => setActive(video.currentTime));
  setActive(0);

  // Silent autoplay while the film is on screen (desktop and mobile). Reduced motion gets a poster only.
  video.muted = true;
  const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce || !("IntersectionObserver" in window)) return;

  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting && entry.intersectionRatio >= 0.35) {
        if (video.paused) safePlay();
      } else if (!entry.isIntersecting && !video.paused) {
        video.pause();
      }
    }
  }, { threshold: [0, 0.35] });
  observer.observe(video);
}
