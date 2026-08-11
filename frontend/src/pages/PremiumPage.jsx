import React, { useEffect, useState } from "react";
import { PaymentAPI, ProfileAPI, errorMessage } from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";
import { loadRazorpayScript } from "../utils/loadRazorpay.js";

export default function PremiumPage() {
  const { user, refreshUser } = useAuth();
  const [plans, setPlans] = useState([]);
  const [orders, setOrders] = useState([]);
  const [busy, setBusy] = useState(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [gatewayMode, setGatewayMode] = useState(null); // set once we know from the first checkout response

  function refresh() {
    PaymentAPI.plans().then(setPlans);
    PaymentAPI.orders().then(setOrders);
  }
  useEffect(refresh, []);

  async function checkout(tier) {
    setBusy(tier);
    setError("");
    setMessage("");
    try {
      const result = await PaymentAPI.checkout(tier);
      setGatewayMode(result.mode);

      if (result.mode === "simulated") {
        setMessage(`Activated ${tier[0].toUpperCase() + tier.slice(1)} until ${new Date(result.plan_expires_at).toLocaleDateString()}.`);
        await refreshUser();
        refresh();
        setBusy(null);
        return;
      }

      // Real Razorpay TEST-mode checkout - opens their own hosted payment
      // page. This app never sees or handles a card number.
      await loadRazorpayScript();
      const rzp = new window.Razorpay({
        key: result.razorpay_key_id,
        amount: result.amount_inr * 100,
        currency: result.currency,
        order_id: result.razorpay_order_id,
        name: "Telugu Matrimony",
        description: `${tier[0].toUpperCase() + tier.slice(1)} plan (TEST MODE)`,
        prefill: { email: user?.email },
        theme: { color: "#7a1e34" },
        handler: async (response) => {
          try {
            const verified = await PaymentAPI.verify({
              plan_tier: tier,
              razorpay_order_id: response.razorpay_order_id,
              razorpay_payment_id: response.razorpay_payment_id,
              razorpay_signature: response.razorpay_signature,
            });
            setMessage(`Payment verified - activated ${tier[0].toUpperCase() + tier.slice(1)} until ${new Date(verified.plan_expires_at).toLocaleDateString()}.`);
            await refreshUser();
            refresh();
          } catch (err) {
            setError(errorMessage(err, "Payment succeeded but verification failed - contact support."));
          } finally {
            setBusy(null);
          }
        },
        modal: { ondismiss: () => setBusy(null) },
      });
      rzp.on("payment.failed", (resp) => {
        setError(`Payment failed: ${resp.error?.description || "unknown error"}`);
        setBusy(null);
      });
      rzp.open();
    } catch (err) {
      setError(errorMessage(err, "Could not complete checkout."));
      setBusy(null);
    }
  }

  async function boost() {
    setBusy("boost");
    setError("");
    try {
      await ProfileAPI.boost();
      setMessage("Your profile is now boosted in search results.");
    } catch (err) {
      setError(errorMessage(err, "Could not boost profile."));
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="page-content" style={{ maxWidth: 900 }}>
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-2)" }}>Premium Plans</h1>
      {gatewayMode === "razorpay" ? (
        <div className="diagnostic-callout" style={{ marginBottom: "var(--space-7)" }}>
          <strong>Razorpay TEST mode</strong> - this opens Razorpay's real hosted checkout, but with test keys.
          No real money moves. Use Razorpay's published test card numbers to try it.
        </div>
      ) : (
        <div className="diagnostic-callout" style={{ marginBottom: "var(--space-7)" }}>
          <strong>Demo checkout</strong> - no payment gateway is connected yet and no card details are collected.
          Clicking "Choose plan" simulates a successful purchase for testing.
        </div>
      )}

      {user && (
        <div className="panel panel-body-sm" style={{ marginBottom: "var(--space-7)" }}>
          Current plan: <strong>{user.plan_tier[0].toUpperCase() + user.plan_tier.slice(1)}</strong>
          {user.plan_expires_at && <span className="field-hint"> · renews/expires {new Date(user.plan_expires_at).toLocaleDateString()}</span>}
          {(user.plan_tier === "diamond" || user.plan_tier === "platinum") && (
            <button className="btn btn-sm btn-gold" style={{ marginLeft: "var(--space-5)" }} disabled={busy === "boost"} onClick={boost}>
              ⚡ Boost my profile
            </button>
          )}
          {user.is_premium && (
            <div className="field-hint" style={{ marginTop: "var(--space-3)" }}>
              📞 {user.phone_reveal_credits} phone reveal{user.phone_reveal_credits === 1 ? "" : "s"} left
              {" · "}✉️ {user.email_reveal_credits} email reveal{user.email_reveal_credits === 1 ? "" : "s"} left
              {" · "}💬 {user.message_credits} message{user.message_credits === 1 ? "" : "s"} left
            </div>
          )}
          {!user.is_premium && (
            <div className="field-hint" style={{ marginTop: "var(--space-3)" }}>
              Free members can't call, message, or view contact details - choose a plan below to unlock these.
            </div>
          )}
        </div>
      )}

      {message && <div className="success-callout" style={{ marginBottom: "var(--space-6)" }}>{message}</div>}
      {error && <div className="diagnostic-callout" style={{ marginBottom: "var(--space-6)" }}>{error}</div>}

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))", gap: "var(--space-7)" }}>
        {plans.map((plan) => (
          <div key={plan.tier} className="panel panel-body">
            <div className="eyebrow">{plan.label}</div>
            <div style={{ fontFamily: "var(--font-display)", fontSize: "var(--text-xl)", color: "var(--maroon-900)", margin: "var(--space-3) 0" }}>
              ₹{plan.amount_inr.toLocaleString("en-IN")}
              <span style={{ fontSize: "var(--text-sm)", color: "var(--ink-500)", fontFamily: "var(--font-body)" }}> / {plan.duration_days} days</span>
            </div>
            <ul style={{ paddingLeft: "var(--space-6)", fontSize: "var(--text-sm)", color: "var(--ink-700)" }}>
              {plan.perks.map((perk) => <li key={perk}>{perk}</li>)}
            </ul>
            <button
              className="btn btn-primary btn-block" style={{ marginTop: "var(--space-5)" }}
              disabled={busy === plan.tier || user?.plan_tier === plan.tier} onClick={() => checkout(plan.tier)}
            >
              {user?.plan_tier === plan.tier ? "Current plan" : busy === plan.tier ? "Processing…" : "Choose plan"}
            </button>
          </div>
        ))}
      </div>

      {orders.length > 0 && (
        <div style={{ marginTop: "var(--space-9)" }}>
          <div className="section-label">Order history</div>
          <div className="stack-sm">
            {orders.map((o) => (
              <div key={o.id} className="panel panel-body-sm row-sm" style={{ justifyContent: "space-between" }}>
                <span>{o.plan_tier[0].toUpperCase() + o.plan_tier.slice(1)} - ₹{o.amount_inr.toLocaleString("en-IN")} <span className="field-hint">({o.gateway})</span></span>
                <span className="field-hint">{new Date(o.created_at).toLocaleDateString()} · {o.status}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
