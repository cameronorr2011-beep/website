import { initViewer } from "./viewer.js";
import { initLightTemplate } from "./light-template.js";
import { initFilm } from "./film.js";

function boot() {
  initLightTemplate();
  initViewer();
  initFilm();
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot, { once: true });
else boot();
