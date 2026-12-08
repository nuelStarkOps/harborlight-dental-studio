/* ==========================================================================
   Harborlight Dental Studio — shared script
   File: assets/js/site.v1.js
   Small, dependency-free progressive enhancement. The site works without it.
   ========================================================================== */
(function () {
  "use strict";

  /* Mobile navigation toggle ------------------------------------------- */
  var toggle = document.querySelector("[data-nav-toggle]");
  var nav = document.querySelector("[data-nav]");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var isOpen = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* Footer year --------------------------------------------------------- */
  var year = document.querySelector("[data-year]");
  if (year) {
    year.textContent = String(new Date().getFullYear());
  }

  /* Contact form demo ---------------------------------------------------
     This form is a visual demo only. It never submits or stores anything. */
  var form = document.querySelector("[data-demo-form]");
  if (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var status = form.querySelector("[data-demo-status]");
      if (status) {
        status.textContent =
          "This is a demo form. Nothing was sent or stored — no data leaves your browser.";
        status.classList.add("is-visible");
      }
    });
  }
})();
