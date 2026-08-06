import React from "react";
import { Link } from "react-router-dom";

function S({ title, children }) {
  return (
    <section style={{ marginBottom: "var(--space-8)" }}>
      <h2 style={{ fontSize: "var(--text-lg)", marginBottom: "var(--space-3)" }}>{title}</h2>
      <div style={{ color: "var(--ink-700)", fontSize: "var(--text-sm)", lineHeight: 1.7 }}>{children}</div>
    </section>
  );
}

export default function PrivacyPage() {
  return (
    <div className="page-content narrow" style={{ maxWidth: 760 }}>
      <div className="eyebrow">Telugu Matrimony</div>
      <h1 style={{ fontSize: "var(--text-xl)", margin: "var(--space-2) 0 var(--space-8)" }}>Privacy Policy</h1>
      <p style={{ color: "var(--ink-500)", fontSize: "var(--text-xs)", marginBottom: "var(--space-8)" }}>
        Last updated: this is a template for a demo application and has not been reviewed by a lawyer.
        Replace with counsel-reviewed policy before a real launch.
      </p>

      <S title="1. What we collect">
        <ul style={{ paddingLeft: "var(--space-6)", margin: 0 }}>
          <li>Account details: email, phone, password (stored as a salted hash, never in plain text).</li>
          <li>Profile details you choose to provide: name, date of birth, physical details, marital status,
            religion, caste, family details, education, occupation, income, horoscope details, and partner
            preferences.</li>
          <li>Photos you upload, and any ID/selfie document submitted for identity verification.</li>
          <li>Usage data: interests sent/received, messages, who viewed your profile, and login activity.</li>
        </ul>
      </S>
      <S title="2. Why we collect it">
        Religion, caste, mother tongue, and horoscope details are collected because they are fields members of
        this community commonly use to filter potential matches - providing them is voluntary except where marked
        required, and you control who can see your photos via your profile's privacy setting.
      </S>
      <S title="3. Who can see it">
        Your approved profile is visible to other approved, opposite-gender members using the Service, per the
        standard matrimony-site model. Identity verification documents are visible only to you and to
        administrators reviewing the request - never to other members. Contact details are never shown on your
        public profile; messaging happens inside the Service.
      </S>
      <S title="4. How long we keep it">
        We retain your data while your account is active. If you delete your account, your profile is removed
        from search immediately; associated records are retained only as needed for safety/moderation history and
        legal compliance.
      </S>
      <S title="5. Your choices">
        You can edit or remove most profile fields and photos at any time from your profile settings, and can
        request account deletion by contacting the administrator. You can also block or report another member
        directly from their profile.
      </S>
      <S title="6. Security">
        Passwords are hashed with bcrypt; sessions use signed tokens. Reasonable technical measures are used to
        protect your data, but no system is 100% secure - please use a strong, unique password.
      </S>
      <S title="7. Contact">
        Questions about this Policy, or requests to access/delete your data, can be sent to the site
        administrator. See also our <Link to="/terms">Terms of Service</Link>.
      </S>
    </div>
  );
}
