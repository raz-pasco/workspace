(() => {
  const toggle = document.getElementById("theme-toggle");

  if (toggle) {
    const updateToggle = (theme) => {
      toggle.setAttribute("aria-checked", String(theme === "dark"));
      const label =
        theme === "dark" ? "Switch to light theme" : "Switch to dark theme";
      toggle.setAttribute("title", label);
    };

    updateToggle(document.documentElement.dataset.theme);

    toggle.addEventListener("click", () => {
      const theme =
        document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = theme;
      localStorage.setItem("mvr-theme", theme);
      updateToggle(theme);
    });
  }

})();
