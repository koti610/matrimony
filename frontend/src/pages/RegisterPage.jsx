import React, { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useAuth } from "../context/AuthContext.jsx";
import { AuthAPI, errorMessage } from "../api/client.js";

export default function RegisterPage() {
  const { t } = useTranslation();
  const { register } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const referralCode = searchParams.get("ref") || "";
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [acceptedTerms, setAcceptedTerms] = useState(false);
  const [captcha, setCaptcha] = useState(null);
  const [captchaAnswer, setCaptchaAnswer] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function loadCaptcha() {
    AuthAPI.getCaptcha().then(setCaptcha);
    setCaptchaAnswer("");
  }
  useEffect(loadCaptcha, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await register({
        email, password, phone: phone || undefined, accepted_terms: acceptedTerms,
        captcha_token: captcha?.token, captcha_answer: captchaAnswer, referral_code: referralCode || undefined,
      });
      navigate("/profile/setup");
    } catch (err) {
      setError(errorMessage(err, "Could not create your account."));
      loadCaptcha();
    } finally {
      setSubmitting(false);
    }
  }

  const canSubmit = email && password.length >= 8 && acceptedTerms && captchaAnswer.trim() && !submitting;

  return (
    <div style={{
      minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center",
      background: "radial-gradient(circle at 80% 10%, var(--gold-100) 0%, var(--cream-50) 55%)",
    }}>
      <form onSubmit={handleSubmit} className="panel panel-body" style={{ width: 420 }}>
        <div style={{ textAlign: "center", marginBottom: "var(--space-8)" }}>
          <div className="eyebrow">{t("brand.name")}</div>
          <h1 style={{ fontSize: "var(--text-xl)", marginTop: "var(--space-2)" }}>{t("home.createProfile")}</h1>
          {referralCode && <div className="field-hint" style={{ marginTop: "var(--space-2)" }}>Invited by a friend (code {referralCode})</div>}
        </div>

        <div className="field-group">
          <label className="field-label">{t("auth.email")}</label>
          <input className="field-input" type="email" autoFocus value={email} onChange={(e) => setEmail(e.target.value)} />
        </div>
        <div className="field-group">
          <label className="field-label">{t("auth.phoneOptional")}</label>
          <input className="field-input" value={phone} onChange={(e) => setPhone(e.target.value)} />
        </div>
        <div className="field-group">
          <label className="field-label">{t("auth.password")}</label>
          <input className="field-input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
          <span className="field-hint">At least 8 characters.</span>
        </div>

        {captcha && (
          <div className="field-group">
            <label className="field-label">{captcha.question}</label>
            <div className="row-sm">
              <input className="field-input" style={{ flex: 1 }} value={captchaAnswer} onChange={(e) => setCaptchaAnswer(e.target.value)} />
              <button type="button" className="btn btn-sm" onClick={loadCaptcha} title="New question">↻</button>
            </div>
          </div>
        )}

        <div className="checkbox-row" style={{ marginBottom: "var(--space-6)" }}>
          <input id="accept-terms" type="checkbox" checked={acceptedTerms} onChange={(e) => setAcceptedTerms(e.target.checked)} />
          <label htmlFor="accept-terms">
            I agree to the <Link to="/terms" target="_blank">{t("footer.terms")}</Link> and <Link to="/privacy" target="_blank">{t("footer.privacy")}</Link>.
          </label>
        </div>

        {error && <div className="diagnostic-callout" style={{ marginBottom: "var(--space-6)" }}>{error}</div>}

        <button className="btn btn-primary btn-block" type="submit" disabled={!canSubmit}>
          {submitting ? t("auth.creatingAccount") : t("auth.createAccount")}
        </button>

        <div style={{ textAlign: "center", marginTop: "var(--space-6)", fontSize: "var(--text-sm)", color: "var(--ink-500)" }}>
          {t("auth.alreadyHaveAccount")} <Link to="/login">{t("auth.signIn")}</Link>
        </div>
      </form>
    </div>
  );
}
