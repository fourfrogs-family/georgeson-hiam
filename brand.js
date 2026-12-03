/* Rana Chura Žába Groda brand touches: adds the "Made by" band at the foot of scrolling pages.
   Skipped on full-screen pages (Wheel, StoryMap), which have no bottom to scroll to. See brand.css. */
(function () {
  var page = (location.pathname.split("/").pop() || "index.html").toLowerCase();
  if (/^(wheel|storymap)/.test(page)) return;
  function add() {
    if (document.querySelector(".ff-band")) return;
    var band = document.createElement("div");
    band.className = "ff-band";
    band.innerHTML =
      '<a href="https://fourfrogs.family/">' +
      '<svg class="ff-frog" viewBox="0 0 64 64" aria-hidden="true"><ellipse cx="32" cy="40" rx="24" ry="17" fill="#cad942"/><circle cx="19" cy="22" r="9" fill="#cad942"/><circle cx="45" cy="22" r="9" fill="#cad942"/><circle cx="19" cy="21" r="4" fill="#f1e7cf"/><circle cx="45" cy="21" r="4" fill="#f1e7cf"/><circle cx="19" cy="21" r="2" fill="#2a1a2c"/><circle cx="45" cy="21" r="2" fill="#2a1a2c"/><path d="M21 43 Q32 51 43 43" fill="none" stroke="#2a1a2c" stroke-width="2.5" stroke-linecap="round"/><ellipse cx="17" cy="58" rx="8" ry="4" fill="#a9b636"/><ellipse cx="47" cy="58" rx="8" ry="4" fill="#a9b636"/></svg>' +
      '<span class="n">Made by Rana Chura Žába Groda</span></a>' +
      '<small>A work in progress</small>';
    document.body.appendChild(band);
    document.documentElement.classList.add("ff-has-band");
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", add); else add();
})();
