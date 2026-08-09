import React, { useState } from "react";
import { useAuth } from "../context/AuthContext.jsx";
import { AuthAPI, errorMessage } from "../api/client.js";

export default function EmailVerificationBanner() {
  const { user, refreshUser } = useAuth();
  const [open, setOpen] = useState(false);
  const [code, setCode] = useState("");
  const [status, setStatus] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (!user || user.email_verified || user.is_admin) return null;

  async function resend() {
    setStatus("");
    try {
      await AuthAPI.requestOtp();
      setStatus("Code sent - check your email.");
      setOpen(true);
    } catch (err) {
      setStatus(errorMessage(err, "Could not send code."));
    }
  }

  async function verify(e) {
    e.preventDefault();
    setSubmitting(true);
    setStatus("");
    try {
      await AuthAPI.verifyOtp(code);
      await refreshUser();
      setOpen(false);
    } catch (err) {
      setStatus(errorMessage(err, "Incorrect code."));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div style={{
      background: "var(--gold-100)", borderBottom: "1px solid var(--border-strong)",
      padding: "var(--space-3) var(--space-9)", fontSize: "var(--text-sm)", color: "var(--maroon-900)",
    }}>
      <div className="row-sm" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
        <span>Please verify your email address to send interests and messages.</span>
        {!open && <button className="btn btn-sm" onClick={resend}>Verify email</button>}
      </div>
      {open && (
        <form onSubmit={verify} className="row-sm" style={{ marginTop: "var(--space-3)" }}>
          <input
            className="field-input" style={{ width: 140 }} placeholder="6-digit code" maxLength={6}
            value={code} onChange={(e) => setCode(e.target.value)}
          />
          <button className="btn btn-sm btn-primary" type="submit" disabled={submitting || code.length !== 6}>
            {submitting ? "Verifying…" : "Submit"}
          </button>
          <button type="button" className="btn btn-sm" onClick={resend}>Resend code</button>
        </form>
      )}
      {status && <div className="field-hint" style={{ marginTop: "var(--space-2)" }}>{status}</div>}
    </div>
  );
}
