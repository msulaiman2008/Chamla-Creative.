const root = document.documentElement;
const themeButton = document.getElementById("theme-button");
const statusText = document.getElementById("status");

function isDark() {
  if (root.dataset.theme) return root.dataset.theme === "dark";
  return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

function updateLabel() {
  themeButton.textContent = isDark() ? "Light mode" : "Dark mode";
}

try {
  const saved = localStorage.getItem("theme");
  if (saved) root.dataset.theme = saved;
} catch (error) {}
updateLabel();

themeButton.addEventListener("click", () => {
  root.dataset.theme = isDark() ? "light" : "dark";
  try { localStorage.setItem("theme", root.dataset.theme); } catch (error) {}
  updateLabel();
});

document.getElementById("share-button").addEventListener("click", async () => {
  try {
    if (navigator.share) {
      await navigator.share({ title: document.title, url: location.href });
    } else {
      await navigator.clipboard.writeText(location.href);
      statusText.textContent = "Link copied.";
    }
  } catch (error) {
    if (error.name !== "AbortError") {
      statusText.textContent = "Couldn’t share. Copy the link from the address bar.";
    }
  }
});

document.getElementById("year").textContent = new Date().getFullYear();
