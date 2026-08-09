import React, { useEffect, useState } from "react";
import { PaymentAPI, ProfileAPI, errorMessage } from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";

export default function PremiumPage() {
  const { user, refreshUser } = useAuth();
  const [plans, setPlans] = useState([]);
  const [orders, setOrders] = useState([]);
  const [busy, setBusy] = useState(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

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
      setMessage(`Activated ${tier[0].toUpperCase() + tier.slice(1)} until ${new Date(result.plan_expires_at).toLocaleDateString()}.`);
      await refreshUser();
      refresh();
    } catch (err) {
      setError(errorMessage(err, "Could not complete checkout."));
    } finally {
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
      <div className="diagnostic-callout" style={{ marginBottom: "var(--space-7)" }}>
        <strong>Demo checkout</strong> - no real payment gateway is connected and no card details are collected.
        Clicking "Choose plan" simulates a successful purchase for testing.
      </div>

      {user && (
        <div className="panel panel-body-sm" style={{ marginBottom: "var(--space-7)" }}>
          Current plan: <strong>{user.plan_tier[0].toUpperCase() + user.plan_tier.slice(1)}</strong>
          {user.plan_expires_at && <span className="field-hint"> · renews/expires {new Date(user.plan_expires_at).toLocaleDateString()}</span>}
          {(user.plan_tier === "diamond" || user.plan_tier === "platinum") && (
            <button className="btn btn-sm btn-gold" style={{ marginLeft: "var(--space-5)" }} disabled={busy === "boost"} onClick={boost}>
              ⚡ Boost my profile
            </button>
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
                <span>{o.plan_tier[0].toUpperCase() + o.plan_tier.slice(1)} - ₹{o.amount_inr.toLocaleString("en-IN")}</span>
                <span className="field-hint">{new Date(o.created_at).toLocaleDateString()} · {o.status}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
