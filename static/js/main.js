
// Simple client-side enhancement:
// - Fetches a cart summary JSON from the Flask API
// - Displays it in the header
// - Caches the latest value in localStorage so it survives refresh / temporary offline

document.addEventListener("DOMContentLoaded", () => {
  const indicator = document.getElementById("cart-summary");
  if (!indicator) return;

  const LS_KEY = "hmp_cart_summary";

  function renderFromCache() {
    const cached = localStorage.getItem(LS_KEY);
    if (!cached) return;
    try {
      const data = JSON.parse(cached);
      indicator.textContent = `Cart: ${data.items} item(s) – £${data.total.toFixed(2)}`;
    } catch (e) {
      // ignore parse errors
    }
  }

  // Show whatever we have in cache immediately
  renderFromCache();

  // Then try to get a fresh value from the API
  fetch("/api/cart/summary")
    .then((res) => res.ok ? res.json() : null)
    .then((data) => {
      if (!data) return;
      indicator.textContent = `Cart: ${data.items} item(s) – £${data.total.toFixed(2)}`;
      localStorage.setItem(LS_KEY, JSON.stringify(data));
    })
    .catch(() => {
      // If offline / error, keep showing cached value if any
    });
});
