import React from "react";

export default function VerifiedBadge({ style }) {
  return (
    <span
      className="pill pill-success"
      title="Identity verified by admin"
      style={{ display: "inline-flex", alignItems: "center", gap: 4, ...style }}
    >
      ✓ Verified
    </span>
  );
}
