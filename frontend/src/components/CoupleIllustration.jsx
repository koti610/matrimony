import React from "react";

export default function CoupleIllustration({ className }) {
  return (
    <svg viewBox="0 0 440 460" className={className} role="img" aria-label="Illustration of a bride and groom">
      <defs>
        <radialGradient id="archGrad" cx="50%" cy="30%" r="80%">
          <stop offset="0%" stopColor="#f7ecd4" />
          <stop offset="100%" stopColor="#fdf9f3" />
        </radialGradient>
        <linearGradient id="skinGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#f0c39a" />
          <stop offset="100%" stopColor="#d99b6c" />
        </linearGradient>
        <linearGradient id="sareeGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#93283f" />
          <stop offset="100%" stopColor="#4a0f20" />
        </linearGradient>
        <linearGradient id="palluGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#e8c98a" />
          <stop offset="100%" stopColor="#a8791f" />
        </linearGradient>
        <linearGradient id="kurtaGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#f8efe1" />
          <stop offset="100%" stopColor="#e8c98a" />
        </linearGradient>
      </defs>

      {/* backdrop arch */}
      <path d="M20,460 V190 A200,200 0 0,1 420,190 V460 Z" fill="url(#archGrad)" />
      <path d="M20,460 V190 A200,200 0 0,1 420,190 V460" fill="none" stroke="#c99a3d" strokeWidth="3" />

      {/* decorative corner florals */}
      <g opacity="0.5" fill="#e8c98a">
        <circle cx="46" cy="70" r="10" /><circle cx="64" cy="58" r="10" /><circle cx="66" cy="82" r="10" /><circle cx="30" cy="88" r="8" />
      </g>
      <g opacity="0.5" fill="#e8c98a">
        <circle cx="394" cy="70" r="10" /><circle cx="376" cy="58" r="10" /><circle cx="374" cy="82" r="10" /><circle cx="410" cy="88" r="8" />
      </g>

      {/* ---- Woman ---- */}
      <g>
        <ellipse cx="155" cy="162" rx="60" ry="64" fill="#3b2416" />
        <path d="M105,470 L105,308 Q105,252 155,238 Q205,252 205,308 L205,470 Z" fill="url(#sareeGrad)" />
        <path d="M128,244 L164,238 L206,470 L172,470 Z" fill="url(#palluGrad)" opacity="0.92" />
        <rect x="140" y="205" width="30" height="35" rx="8" fill="url(#skinGrad)" />
        <circle cx="155" cy="180" r="50" fill="url(#skinGrad)" />
        <path d="M107,168 Q155,116 203,168 L203,150 Q155,100 107,150 Z" fill="#3b2416" />
        <line x1="155" y1="118" x2="155" y2="168" stroke="#2a1810" strokeWidth="2" />
        <circle cx="155" cy="112" r="20" fill="#3b2416" />
        <circle cx="155" cy="193" r="4.5" fill="#7a1e34" />
        <path d="M132,199 Q138,194 144,199" fill="none" stroke="#2b1c14" strokeWidth="2" strokeLinecap="round" />
        <path d="M166,199 Q172,194 178,199" fill="none" stroke="#2b1c14" strokeWidth="2" strokeLinecap="round" />
        <ellipse cx="138" cy="207" rx="5.5" ry="4" fill="#2b1c14" />
        <ellipse cx="172" cy="207" rx="5.5" ry="4" fill="#2b1c14" />
        <path d="M154,215 Q155,221 152,224" fill="none" stroke="#c98a5c" strokeWidth="1.6" strokeLinecap="round" />
        <path d="M140,229 Q155,238 170,229" fill="none" stroke="#7a1e34" strokeWidth="2.4" strokeLinecap="round" />
        <ellipse cx="128" cy="215" rx="6" ry="4" fill="#f2b6b0" opacity="0.5" />
        <ellipse cx="182" cy="215" rx="6" ry="4" fill="#f2b6b0" opacity="0.5" />
        <path d="M110,210 q-6,10 0,20" fill="none" stroke="#c99a3d" strokeWidth="3" strokeLinecap="round" />
        <path d="M200,210 q6,10 0,20" fill="none" stroke="#c99a3d" strokeWidth="3" strokeLinecap="round" />
        <path d="M138,238 Q155,246 172,238" fill="none" stroke="#c99a3d" strokeWidth="2.5" />
        <circle cx="155" cy="248" r="4" fill="#c99a3d" />
      </g>

      {/* ---- Man ---- */}
      <g>
        <path d="M215,470 L215,312 Q215,258 285,242 Q355,258 355,312 L355,470 Z" fill="url(#kurtaGrad)" stroke="#c99a3d" strokeWidth="1.5" />
        <path d="M267,257 Q285,247 303,257 L298,272 Q285,264 272,272 Z" fill="#7a1e34" />
        <line x1="285" y1="272" x2="285" y2="440" stroke="#c99a3d" strokeWidth="1.5" />
        <circle cx="285" cy="300" r="3" fill="#c99a3d" /><circle cx="285" cy="330" r="3" fill="#c99a3d" /><circle cx="285" cy="360" r="3" fill="#c99a3d" />
        <rect x="270" y="215" width="30" height="35" rx="8" fill="url(#skinGrad)" />
        <circle cx="285" cy="182" r="50" fill="url(#skinGrad)" />
        <path d="M237,172 Q285,124 333,172 Q333,150 285,136 Q237,150 237,172 Z" fill="#241610" />
        <path d="M262,201 Q268,196 274,201" fill="none" stroke="#2b1c14" strokeWidth="2" strokeLinecap="round" />
        <path d="M296,201 Q302,196 308,201" fill="none" stroke="#2b1c14" strokeWidth="2" strokeLinecap="round" />
        <ellipse cx="268" cy="209" rx="5.5" ry="4" fill="#2b1c14" />
        <ellipse cx="302" cy="209" rx="5.5" ry="4" fill="#2b1c14" />
        <path d="M284,217 Q285,223 282,226" fill="none" stroke="#c98a5c" strokeWidth="1.6" strokeLinecap="round" />
        <path d="M270,229 Q285,233 300,229" fill="none" stroke="#3b2416" strokeWidth="2.2" strokeLinecap="round" />
        <path d="M268,238 Q285,247 302,238" fill="none" stroke="#7a1e34" strokeWidth="2.4" strokeLinecap="round" />
      </g>

      {/* connecting heart */}
      <circle cx="220" cy="380" r="26" fill="#e8c98a" opacity="0.35" />
      <path d="M220,392 C204,378 208,360 220,366 C232,360 236,378 220,392 Z" fill="#c99a3d" />
    </svg>
  );
}
