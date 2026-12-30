/* Tabs for the dashboard. Each tab has its own link, such as index.html#metro. */
(function () {
  const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
  const panelOf = (tab) => document.getElementById(tab.getAttribute("aria-controls"));

  function show(tab) {
    tabs.forEach((t) => {
      const selected = t === tab;
      t.setAttribute("aria-selected", selected);
      t.tabIndex = selected ? 0 : -1;
      panelOf(t).hidden = !selected;
    });
    // Charts in a hidden tab can't measure their width, so size them now
    panelOf(tab).querySelectorAll(".js-plotly-plot").forEach((c) => Plotly.Plots.resize(c));
    tab.scrollIntoView({ block: "nearest", inline: "nearest" });
  }

  function showFromLink() {
    const tab = tabs.find((t) => "#" + t.getAttribute("aria-controls") === location.hash);
    if (tab) show(tab);
  }

  tabs.forEach((tab, i) => {
    tab.addEventListener("click", () => {
      history.replaceState(null, "", "#" + tab.getAttribute("aria-controls"));
      show(tab);
    });
    tab.addEventListener("keydown", (e) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!step) return;
      const next = tabs[(i + step + tabs.length) % tabs.length];
      next.focus();
      next.click();
    });
  });
  window.addEventListener("hashchange", showFromLink);
  showFromLink();

  // Popup on page load. Closes with either button, a click outside it, or Esc.
  const tip = document.getElementById("tip");
  tip.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => tip.close()));
  tip.addEventListener("click", (e) => {
    const box = tip.getBoundingClientRect();
    const inside = e.clientX >= box.left && e.clientX <= box.right &&
                   e.clientY >= box.top && e.clientY <= box.bottom;
    if (!inside) tip.close();
  });
  tip.showModal();

  // On touch screens, dragging should scroll the page instead of zooming a chart
  if (window.matchMedia("(pointer: coarse)").matches) {
    document.querySelectorAll(".js-plotly-plot").forEach((c) => Plotly.relayout(c, { dragmode: false }));
  }
})();
