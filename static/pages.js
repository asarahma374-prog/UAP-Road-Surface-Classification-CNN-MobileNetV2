"use strict";

const cursorToggle = document.querySelector("#cursor-toggle");
if (cursorToggle) {
  function applyCursor(enabled) {
    document.body.dataset.cursor = enabled ? "pastel" : "native";
    cursorToggle.setAttribute("aria-pressed", String(enabled));
  }

  try {
    applyCursor(localStorage.getItem("roadscope-cursor") !== "native");
  } catch {
    applyCursor(true);
  }
  cursorToggle.hidden = false;

  cursorToggle.addEventListener("click", () => {
    const enabled = document.body.dataset.cursor !== "pastel";
    applyCursor(enabled);
    try {
      localStorage.setItem("roadscope-cursor", enabled ? "pastel" : "native");
    } catch {
      // The current page still works when browser storage is unavailable.
    }
  });
}

const chartDialog = document.querySelector("#plot-dialog");
if (chartDialog && typeof chartDialog.showModal === "function") {
  const previewImage = document.querySelector("#plot-preview");
  const title = document.querySelector("#plot-title");
  const closeButton = document.querySelector("#close-plot");

  for (const link of document.querySelectorAll(".plot-link")) {
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      previewImage.src = link.href;
      previewImage.alt = link.querySelector("img").alt;
      title.textContent = previewImage.alt;
      chartDialog.showModal();
    });
  }

  closeButton.addEventListener("click", () => chartDialog.close());
  chartDialog.addEventListener("click", event => {
    if (event.target !== chartDialog) return;
    const bounds = chartDialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right ||
        event.clientY < bounds.top || event.clientY > bounds.bottom) {
      chartDialog.close();
    }
  });
}
