import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { AuthAPI, errorMessage } from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";

export default function ForgotPasswordPage() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const { refreshUser } = useAuth();
  const [step, setStep] = useState("request"); // request | reset
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function requestCode(e) {
    e.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      await AuthAPI.forgotPassword(email);
      setInfo("If that email has an account, a reset code has been sent.");
      setStep("reset");
    } catch (err) {
      setError(errorMessage(err, "Could not request a reset code."));
    } finally {
      setSubmitting(false);
    }
  }

  async function resetPassword(e) {
    e.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      const data = await AuthAPI.resetPassword({ email, code, new_password: newPassword });
      localStorage.setItem("matrimony_token", data.access_token);
      await refreshUser();
      navigate("/search");
    } catch (err) {
      setError(errorMessage(err, "Could not reset password."));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div style={{
      minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center",
      background: "radial-gradient(circle at 20% 10%, var(--gold-100) 0%, var(--cream-50) 55%)",
    }}>
      <form onSubmit={step === "request" ? requestCode : resetPassword} className="panel panel-body" style={{ width: 400 }}>
        <div style={{ textAlign: "center", marginBottom: "var(--space-8)" }}>
          <div className="eyebrow">{t("brand.name")}</div>
          <h1 style={{ fontSize: "var(--text-xl)", marginTop: "var(--space-2)" }}>{t("auth.resetPassword")}</h1>
        </div>

        <div className="field-group">
          <label className="field-label">{t("auth.email")}</label>
          <input
            className="field-input" type="email" autoFocus value={email} disabled={step === "reset"}
            onChange={(e) => setEmail(e.target.value)}
          />
        </div>

        {step === "reset" && (
          <>
            <div className="field-group">
              <label className="field-label">Reset code</label>
              <input className="field-input" maxLength={6} value={code} onChange={(e) => setCode(e.target.value)} />
            </div>
            <div className="field-group">
              <label className="field-label">New password</label>
              <input className="field-input" type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
              <span className="field-hint">At least 8 characters.</span>
            </div>
          </>
        )}

        {info && <div className="success-callout" style={{ marginBottom: "var(--space-6)" }}>{info}</div>}
        {error && <div className="diagnostic-callout" style={{ marginBottom: "var(--space-6)" }}>{error}</div>}

        <button
          className="btn btn-primary btn-block" type="submit"
          disabled={submitting || !email || (step === "reset" && (code.length !== 6 || newPassword.length < 8))}
        >
          {step === "request" ? (submitting ? "Sending…" : "Send reset code") : (submitting ? "Resetting…" : "Reset password")}
        </button>

        <div style={{ textAlign: "center", marginTop: "var(--space-6)", fontSize: "var(--text-sm)", color: "var(--ink-500)" }}>
          <Link to="/login">{t("auth.backToSignIn")}</Link>
        </div>
      </form>
    </div>
  );
}
