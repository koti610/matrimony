import React from "react";
import { Link } from "react-router-dom";

export default function ProfileCard({ profile }) {
  const initials = (profile.full_name || "?").split(" ").map((w) => w[0]).slice(0, 2).join("").toUpperCase();
  return (
    <Link to={`/profile/${profile.id}`} className="profile-card">
      <div className="profile-photo">
        {profile.primary_photo ? <img src={profile.primary_photo} alt={profile.full_name} /> : <span className="profile-photo-initials">{initials}</span>}
      </div>
      <div className="profile-card-body">
        <div className="profile-card-name">{profile.full_name}{profile.age ? `, ${profile.age}` : ""}</div>
        <div className="profile-card-meta">{[profile.height_cm && `${profile.height_cm} cm`, profile.religion, profile.caste].filter(Boolean).join(" · ")}</div>
        <div className="profile-card-meta">{[profile.city, profile.state].filter(Boolean).join(", ")}</div>
        <div className="profile-card-meta">{[profile.highest_education, profile.occupation].filter(Boolean).join(" · ")}</div>
      </div>
    </Link>
  );
}
