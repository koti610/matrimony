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

export default function TermsPage() {
  return (
    <div className="page-content narrow" style={{ maxWidth: 760 }}>
      <div className="eyebrow">Telugu Matrimony</div>
      <h1 style={{ fontSize: "var(--text-xl)", margin: "var(--space-2) 0 var(--space-8)" }}>Terms of Service</h1>
      <p style={{ color: "var(--ink-500)", fontSize: "var(--text-xs)", marginBottom: "var(--space-8)" }}>
        Last updated: this is a template for a demo application and has not been reviewed by a lawyer.
        Replace with counsel-reviewed terms before a real launch.
      </p>

      <S title="1. Who this applies to">
        These Terms govern your use of Telugu Matrimony ("the Service"). By creating an account you agree to these
        Terms and to our <Link to="/privacy">Privacy Policy</Link>. You must be at least 18 years old to register.
      </S>
      <S title="2. Your account">
        You're responsible for the accuracy of the information on your profile and for keeping your password
        confidential. One person may not maintain more than one active profile except where a profile is
        explicitly created by a parent, sibling, relative, or friend on behalf of the person it represents.
      </S>
      <S title="3. Member conduct">
        You agree not to: post false or misleading information; upload photos of anyone other than yourself
        without consent; harass, threaten, or impersonate another member; solicit money or use the Service for
        commercial promotion; or attempt to circumvent moderation, verification, or safety features. Violations
        may result in profile suspension.
      </S>
      <S title="4. Profile moderation & verification">
        New profiles are reviewed before appearing in search. The "Verified" badge reflects that an administrator
        manually reviewed identity evidence you submitted - it is not a guarantee and does not replace your own
        judgment when communicating with other members.
      </S>
      <S title="5. Content you submit">
        You retain ownership of the photos and text you upload, and grant us a license to display them to other
        members as necessary to operate the Service. You may remove your content or delete your account at any
        time from your profile settings.
      </S>
      <S title="6. Premium features">
        Some features (e.g. unlimited daily interests, seeing who viewed your profile) may be limited for free
        members. Premium status in this application is currently granted manually and is not tied to a live
        payment system.
      </S>
      <S title="7. Termination">
        We may suspend or terminate accounts that violate these Terms, submit fraudulent verification evidence, or
        are reported and confirmed to be fake or abusive.
      </S>
      <S title="8. Disclaimer">
        The Service helps members find and communicate with potential matches; it does not perform background
        checks beyond the identity verification described above, and does not guarantee the accuracy of any
        member's claims. Exercise your own judgment, especially before sharing financial information or meeting
        in person.
      </S>
      <S title="9. Contact">
        Questions about these Terms can be sent to the site administrator.
      </S>
    </div>
  );
}
