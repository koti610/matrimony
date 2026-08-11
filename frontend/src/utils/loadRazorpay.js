// Loads Razorpay's own checkout script on demand - only fetched when a
// real (test-mode) checkout actually starts, never on pages that don't
// need it. This is Razorpay's standard client-side integration script;
// their hosted Checkout page (not this app) is what actually collects
// card details.
let loadPromise = null;

export function loadRazorpayScript() {
  if (window.Razorpay) return Promise.resolve(true);
  if (loadPromise) return loadPromise;
  loadPromise = new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = "https://checkout.razorpay.com/v1/checkout.js";
    script.onload = () => resolve(true);
    script.onerror = () => reject(new Error("Could not load Razorpay checkout script."));
    document.body.appendChild(script);
  });
  return loadPromise;
}
