import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { SearchAPI, errorMessage } from "../api/client.js";
import ProfileCard from "../components/ProfileCard.jsx";
import { RELIGIONS, MARITAL_STATUSES, MOTHER_TONGUES, INDIAN_STATES } from "../constants/profileOptions.js";

function CheckboxGroup({ label, options, values, onChange }) {
  function toggle(value) {
    onChange(values.includes(value) ? values.filter((v) => v !== value) : [...values, value]);
  }
  return (
    <div className="field-group">
      <label className="field-label">{label}</label>
      <div className="row-sm" style={{ flexWrap: "wrap" }}>
        {options.map((o) => {
          const value = typeof o === "string" ? o : o.value;
          const optLabel = typeof o === "string" ? o : o.label;
          return (
            <label key={value} className="checkbox-row" style={{ fontSize: "var(--text-xs)" }}>
              <input type="checkbox" checked={values.includes(value)} onChange={() => toggle(value)} />
              {optLabel}
            </label>
          );
        })}
      </div>
    </div>
  );
}

const emptyFilters = {
  q: "", age_min: "", age_max: "", height_min_cm: "", height_max_cm: "",
  marital_status: [], religion: [], caste: [], mother_tongue: [],
  city: "", state: "", highest_education: "", occupation: "", income_min: "",
  page: 1, page_size: 20,
};

function toApiFilters(f) {
  const out = { ...f };
  for (const k of ["age_min", "age_max", "height_min_cm", "height_max_cm", "income_min"]) {
    out[k] = out[k] === "" ? null : Number(out[k]);
  }
  for (const k of ["marital_status", "religion", "caste", "mother_tongue"]) {
    out[k] = out[k].length ? out[k] : null;
  }
  for (const k of ["city", "state", "highest_education", "occupation", "q"]) {
    out[k] = out[k] || null;
  }
  return out;
}

export default function SearchPage() {
  const { t } = useTranslation();
  const [filters, setFilters] = useState(emptyFilters);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function runSearch(nextFilters) {
    setLoading(true);
    setError("");
    SearchAPI.search(toApiFilters(nextFilters))
      .then(setResult)
      .catch((err) => setError(errorMessage(err, "Could not load matches.")))
      .finally(() => setLoading(false));
  }

  useEffect(() => { runSearch(filters); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  function set(field) { return (value) => setFilters((f) => ({ ...f, [field]: value })); }

  function applyFilters(e) {
    e?.preventDefault();
    const next = { ...filters, page: 1 };
    setFilters(next);
    runSearch(next);
  }

  function goToPage(page) {
    const next = { ...filters, page };
    setFilters(next);
    runSearch(next);
  }

  const totalPages = result ? Math.max(1, Math.ceil(result.total / filters.page_size)) : 1;

  return (
    <div className="page-content">
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-2)" }}>{t("pages.findYourMatch")}</h1>
      <p style={{ color: "var(--ink-500)", marginBottom: "var(--space-7)" }}>Search is opposite-gender, approved profiles only - just like a real matrimony site.</p>

      <form onSubmit={applyFilters} className="panel panel-body" style={{ marginBottom: "var(--space-8)" }}>
        <div className="form-grid">
          <div className="field-group">
            <label className="field-label">Search</label>
            <input className="field-input" placeholder="Name, city, occupation..." value={filters.q} onChange={(e) => set("q")(e.target.value)} />
          </div>
          <div className="field-group">
            <label className="field-label">Age min</label>
            <input className="field-input" type="number" value={filters.age_min} onChange={(e) => set("age_min")(e.target.value)} />
          </div>
          <div className="field-group">
            <label className="field-label">Age max</label>
            <input className="field-input" type="number" value={filters.age_max} onChange={(e) => set("age_max")(e.target.value)} />
          </div>
          <div className="field-group">
            <label className="field-label">Height min (cm)</label>
            <input className="field-input" type="number" value={filters.height_min_cm} onChange={(e) => set("height_min_cm")(e.target.value)} />
          </div>
          <div className="field-group">
            <label className="field-label">Height max (cm)</label>
            <input className="field-input" type="number" value={filters.height_max_cm} onChange={(e) => set("height_max_cm")(e.target.value)} />
          </div>
          <div className="field-group">
            <label className="field-label">City</label>
            <input className="field-input" value={filters.city} onChange={(e) => set("city")(e.target.value)} />
          </div>
          <div className="field-group">
            <label className="field-label">State</label>
            <select className="field-select" value={filters.state} onChange={(e) => set("state")(e.target.value)}>
              <option value="">Any state</option>
              {INDIAN_STATES.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div className="field-group">
            <label className="field-label">Caste (comma separated)</label>
            <input
              className="field-input" value={filters.caste.join(", ")}
              onChange={(e) => set("caste")(e.target.value ? e.target.value.split(",").map((s) => s.trim()).filter(Boolean) : [])}
            />
          </div>
          <div className="field-group">
            <label className="field-label">Education</label>
            <input className="field-input" value={filters.highest_education} onChange={(e) => set("highest_education")(e.target.value)} />
          </div>
        </div>

        <div className="row-sm" style={{ flexWrap: "wrap", alignItems: "flex-start", gap: "var(--space-7)", marginBottom: "var(--space-6)" }}>
          <CheckboxGroup label="Religion" options={RELIGIONS} values={filters.religion} onChange={set("religion")} />
          <CheckboxGroup label="Mother tongue" options={MOTHER_TONGUES} values={filters.mother_tongue} onChange={set("mother_tongue")} />
          <CheckboxGroup label="Marital status" options={MARITAL_STATUSES} values={filters.marital_status} onChange={set("marital_status")} />
        </div>

        <div className="row-sm">
          <button className="btn btn-primary" type="submit">Search</button>
          <button className="btn" type="button" onClick={() => { setFilters(emptyFilters); runSearch(emptyFilters); }}>Reset</button>
        </div>
      </form>

      {error && <div className="diagnostic-callout" style={{ marginBottom: "var(--space-6)" }}>{error}</div>}
      {loading && <div className="empty-state">Searching…</div>}
      {!loading && result && result.results.length === 0 && <div className="empty-state">No matches found. Try widening your filters.</div>}

      {!loading && result && result.results.length > 0 && (
        <>
          <div style={{ color: "var(--ink-500)", fontSize: "var(--text-sm)", marginBottom: "var(--space-5)" }}>{result.total} match{result.total === 1 ? "" : "es"} found</div>
          <div className="profile-grid">
            {result.results.map((p) => <ProfileCard key={p.id} profile={p} />)}
          </div>
          {totalPages > 1 && (
            <div className="row-sm" style={{ justifyContent: "center", marginTop: "var(--space-8)" }}>
              <button className="btn btn-sm" disabled={filters.page <= 1} onClick={() => goToPage(filters.page - 1)}>Previous</button>
              <span style={{ fontSize: "var(--text-sm)", color: "var(--ink-500)" }}>Page {filters.page} of {totalPages}</span>
              <button className="btn btn-sm" disabled={filters.page >= totalPages} onClick={() => goToPage(filters.page + 1)}>Next</button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
