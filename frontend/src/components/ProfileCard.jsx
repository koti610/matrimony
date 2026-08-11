import React from "react";
import { Link } from "react-router-dom";
import VerifiedBadge from "./VerifiedBadge.jsx";

export default function ProfileCard({ profile }) {
  const initials = (profile.full_name || "?").split(" ").map((w) => w[0]).slice(0, 2).join("").toUpperCase();
  return (
    <Link to={`/profile/${profile.id}`} className="profile-card" style={{ position: "relative" }}>
      {profile.is_boosted && (
        <span className="pill pill-gold" style={{ position: "absolute", top: 10, right: 10, zIndex: 1 }}>⚡ Boosted</span>
      )}
      <div className="profile-photo">
        {profile.primary_photo ? <img src={profile.primary_photo} alt={profile.full_name} /> : <span className="profile-photo-initials">{initials}</span>}
      </div>
      <div className="profile-card-body">
        <div className="profile-card-name row-sm" style={{ gap: 6 }}>
          <span>{profile.full_name}{profile.age ? `, ${profile.age}` : ""}</span>
          {profile.is_verified && <VerifiedBadge style={{ fontSize: 9, padding: "1px 6px" }} />}
        </div>
        <div className="profile-card-meta">{[profile.height_cm && `${profile.height_cm} cm`, profile.religion, profile.caste].filter(Boolean).join(" · ")}</div>
        <div className="profile-card-meta">{[profile.city, profile.state].filter(Boolean).join(", ")}</div>
        <div className="profile-card-meta">{[profile.highest_education, profile.occupation].filter(Boolean).join(" · ")}</div>
        {profile.compatibility_percentage != null && (
          <div className="profile-card-meta" style={{ color: "var(--maroon-700)", fontWeight: 700, marginTop: 4 }}>
            {profile.compatibility_percentage}% match
          </div>
        )}
      </div>
    </Link>
  );
}
