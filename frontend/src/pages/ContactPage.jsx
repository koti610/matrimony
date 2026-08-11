import React, { useState } from "react";
import { ContactAPI, errorMessage } from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";

export default function ContactPage() {
  const { user } = useAuth();
  const [form, setForm] = useState({ name: "", email: user?.email || "", subject: "", message: "" });
  const [submitting, setSubmitting] = useState(false);
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");

  async function submit(e) {
    e.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      await ContactAPI.submit(form);
      setDone(true);
    } catch (err) {
      setError(errorMessage(err, "Could not send your message."));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page-content narrow">
      <div className="eyebrow">Telugu Matrimony</div>
      <h1 style={{ fontSize: "var(--text-xl)", margin: "var(--space-2) 0 var(--space-7)" }}>Contact & Support</h1>

      {done ? (
        <div className="success-callout">Thanks - your message has been sent. We'll get back to you at {form.email}.</div>
      ) : (
        <form onSubmit={submit} className="panel panel-body">
          <div className="form-grid">
            <div className="field-group">
              <label className="field-label">Your name</label>
              <input className="field-input" required value={form.name} onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))} />
            </div>
            <div className="field-group">
              <label className="field-label">Email</label>
              <input className="field-input" type="email" required value={form.email} onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))} />
            </div>
          </div>
          <div className="field-group">
            <label className="field-label">Subject</label>
            <input className="field-input" required value={form.subject} onChange={(e) => setForm((f) => ({ ...f, subject: e.target.value }))} />
          </div>
          <div className="field-group">
            <label className="field-label">Message</label>
            <textarea className="field-textarea" rows={6} required value={form.message} onChange={(e) => setForm((f) => ({ ...f, message: e.target.value }))} />
          </div>
          {error && <div className="diagnostic-callout" style={{ marginBottom: "var(--space-6)" }}>{error}</div>}
          <button className="btn btn-primary" type="submit" disabled={submitting}>{submitting ? "Sending…" : "Send message"}</button>
        </form>
      )}
    </div>
  );
}
