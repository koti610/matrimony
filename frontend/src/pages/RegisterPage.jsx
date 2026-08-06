import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";
import { errorMessage } from "../api/client.js";

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await register(email, password, phone);
      navigate("/profile/setup");
    } catch (err) {
      setError(errorMessage(err, "Could not create your account."));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div style={{
      minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center",
      background: "radial-gradient(circle at 80% 10%, var(--gold-100) 0%, var(--cream-50) 55%)",
    }}>
      <form onSubmit={handleSubmit} className="panel panel-body" style={{ width: 420 }}>
        <div style={{ textAlign: "center", marginBottom: "var(--space-8)" }}>
          <div className="eyebrow">Telugu Matrimony</div>
          <h1 style={{ fontSize: "var(--text-xl)", marginTop: "var(--space-2)" }}>Create your free profile</h1>
        </div>

        <div className="field-group">
          <label className="field-label">Email</label>
          <input className="field-input" type="email" autoFocus value={email} onChange={(e) => setEmail(e.target.value)} />
        </div>
        <div className="field-group">
          <label className="field-label">Phone (optional)</label>
          <input className="field-input" value={phone} onChange={(e) => setPhone(e.target.value)} />
        </div>
        <div className="field-group">
          <label className="field-label">Password</label>
          <input className="field-input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
          <span className="field-hint">At least 8 characters.</span>
        </div>

        {error && <div className="diagnostic-callout" style={{ marginBottom: "var(--space-6)" }}>{error}</div>}

        <button className="btn btn-primary btn-block" type="submit" disabled={submitting || !email || password.length < 8}>
          {submitting ? "Creating account…" : "Create account"}
        </button>

        <div style={{ textAlign: "center", marginTop: "var(--space-6)", fontSize: "var(--text-sm)", color: "var(--ink-500)" }}>
          Already have an account? <Link to="/login">Sign in</Link>
        </div>
      </form>
    </div>
  );
}
