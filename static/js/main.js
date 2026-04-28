console.log("main.js loaded");

document.addEventListener("DOMContentLoaded", function () {
  const navLinks = document.querySelectorAll(".nav-link");
  const contentArea = document.getElementById("content-area");

  function setActiveLink(currentUrl) {
    navLinks.forEach((link) => {
      link.classList.remove("text-yellow-300", "underline", "font-bold");
      if (link.dataset.url === currentUrl) {
        link.classList.add("text-yellow-300", "underline", "font-bold");
      }
    });
  }

  function bindHomeInteractions() {
    const formWrapper = document.getElementById("airport-form-wrapper");
    const toggleBtn = document.getElementById("toggle-airport-form");
    const closeBtn = document.getElementById("close-airport-form");
    const cancelBtn = document.getElementById("cancel-airport-form");

    console.log("bindHomeInteractions called");
    console.log({ formWrapper, toggleBtn, closeBtn, cancelBtn });

    if (!formWrapper || !toggleBtn) {
      console.log("Missing formWrapper or toggleBtn");
      return;
    }

    toggleBtn.onclick = function () {
      console.log("Add Airport clicked");
      formWrapper.classList.remove("hidden");
      formWrapper.classList.add("block");
    };

    if (closeBtn) {
      closeBtn.onclick = function () {
        formWrapper.classList.remove("block");
        formWrapper.classList.add("hidden");
      };
    }

    if (cancelBtn) {
      cancelBtn.onclick = function () {
        formWrapper.classList.remove("block");
        formWrapper.classList.add("hidden");
      };
    }
  }

  function loadPage(url, push = true) {
    if (!contentArea) return;

    contentArea.classList.add("opacity-50");

    fetch(url, {
      headers: {
        "X-Requested-With": "XMLHttpRequest",
      },
    })
      .then((response) => response.text())
      .then((data) => {
        contentArea.innerHTML = data;
        contentArea.classList.remove("opacity-50");

        if (push) {
          history.pushState({ path: url }, "", url);
        }

        setActiveLink(url);
        bindHomeInteractions();
      })
      .catch((error) => {
        console.error("AJAX load failed:", error);
        contentArea.classList.remove("opacity-50");
      });
  }

  navLinks.forEach((link) => {
    link.addEventListener("click", function (e) {
      e.preventDefault();
      loadPage(this.dataset.url);
    });
  });

  window.addEventListener("popstate", function () {
    loadPage(window.location.pathname, false);
  });

  setActiveLink(window.location.pathname);
  bindHomeInteractions();
});