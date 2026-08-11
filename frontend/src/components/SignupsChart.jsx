import React, { useState } from "react";

const BAR_COLOR = "#93283f"; // var(--maroon-700) - single series, no categorical palette needed
const HEIGHT = 140;
const BAR_GAP = 3;

export default function SignupsChart({ data }) {
  const [hover, setHover] = useState(null);
  const max = Math.max(1, ...data.map((d) => d.count));
  const barWidth = `calc((100% - ${BAR_GAP * (data.length - 1)}px) / ${data.length})`;

  return (
    <div>
      <div style={{ display: "flex", alignItems: "flex-end", height: HEIGHT, gap: BAR_GAP }}>
        {data.map((d, i) => {
          const h = Math.max(2, Math.round((d.count / max) * (HEIGHT - 4)));
          return (
            <div
              key={d.date}
              onMouseEnter={() => setHover(i)}
              onMouseLeave={() => setHover((h2) => (h2 === i ? null : h2))}
              style={{ width: barWidth, height: HEIGHT, display: "flex", alignItems: "flex-end", cursor: "default" }}
            >
              <div
                style={{
                  width: "100%", height: h, background: hover === i ? "#7a1e34" : BAR_COLOR,
                  borderRadius: "4px 4px 0 0", transition: "background 0.1s",
                }}
                title={`${d.date}: ${d.count} signup${d.count === 1 ? "" : "s"}`}
              />
            </div>
          );
        })}
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", marginTop: "var(--space-2)", fontSize: 10, color: "var(--ink-300)" }}>
        <span>{data[0]?.date}</span>
        <span>{data[data.length - 1]?.date}</span>
      </div>
      <div style={{ marginTop: "var(--space-3)", fontSize: "var(--text-sm)", color: "var(--ink-700)", minHeight: 20 }}>
        {hover !== null ? (
          <strong>{data[hover].date}: {data[hover].count} signup{data[hover].count === 1 ? "" : "s"}</strong>
        ) : (
          <span className="field-hint">Hover a bar for the exact count.</span>
        )}
      </div>
    </div>
  );
}
