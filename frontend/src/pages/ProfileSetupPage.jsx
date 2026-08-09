import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { ProfileAPI, AuthAPI, errorMessage } from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";
import NotificationSetup from "../components/NotificationSetup.jsx";
import {
  RELIGIONS, MARITAL_STATUSES, PHYSICAL_STATUSES, FAMILY_TYPES, FAMILY_STATUSES,
  EMPLOYED_IN, DOSHAM_OPTIONS, PROFILE_CREATED_BY, MOTHER_TONGUES, INDIAN_STATES,
} from "../constants/profileOptions.js";

const asOptions = (values) => values.map((v) => ({ value: v, label: v }));

const STEPS = ["Personal", "Family", "Education & Career", "Horoscope", "Partner Preferences", "Photos"];

const emptyForm = {
  full_name: "", gender: "male", date_of_birth: "", height_cm: "", weight_kg: "", marital_status: "never_married",
  mother_tongue: "Telugu", religion: "Hindu", caste: "", sub_caste: "", physical_status: "normal",
  profile_created_by: "self", about_me: "", country: "India", state: "", city: "",
  father_name: "", father_occupation: "", mother_name: "", mother_occupation: "", siblings_count: "",
  family_type: "nuclear", family_status: "middle_class", native_place: "",
  highest_education: "", education_detail: "", occupation: "", occupation_detail: "",
  employed_in: "private", annual_income: "",
  birth_time: "", birth_place: "", star_nakshatra: "", raasi_moon_sign: "", gothram: "", dosham: "not_sure",
  pref_age_min: "", pref_age_max: "", pref_height_min_cm: "", pref_height_max_cm: "",
  pref_marital_status: [], pref_religion: [], pref_caste: [],
  pref_education: "", pref_occupation: "", pref_income_min: "", pref_location: "",
  photo_privacy: "all_members",
};

function Field({ label, children, hint }) {
  return (
    <div className="field-group">
      <label className="field-label">{label}</label>
      {children}
      {hint && <span className="field-hint">{hint}</span>}
    </div>
  );
}

function TextField({ label, value, onChange, type = "text", hint }) {
  return (
    <Field label={label} hint={hint}>
      <input className="field-input" type={type} value={value ?? ""} onChange={(e) => onChange(e.target.value)} />
    </Field>
  );
}

function SelectField({ label, value, onChange, options }) {
  return (
    <Field label={label}>
      <select className="field-select" value={value ?? ""} onChange={(e) => onChange(e.target.value)}>
        {options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
      </select>
    </Field>
  );
}

function MultiTagField({ label, values, onChange, placeholder }) {
  const [draft, setDraft] = useState("");
  function add() {
    const v = draft.trim();
    if (v && !values.includes(v)) onChange([...values, v]);
    setDraft("");
  }
  return (
    <Field label={label}>
      <div className="row-sm" style={{ flexWrap: "wrap", marginBottom: values.length ? "var(--space-2)" : 0 }}>
        {values.map((v) => (
          <span key={v} className="pill pill-gold" style={{ cursor: "pointer" }} onClick={() => onChange(values.filter((x) => x !== v))}>
            {v} ✕
          </span>
        ))}
      </div>
      <div className="row-sm">
        <input className="field-input" placeholder={placeholder} value={draft} onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); add(); } }} />
        <button type="button" className="btn btn-sm" onClick={add}>Add</button>
      </div>
    </Field>
  );
}

function PhoneVerification() {
  const { user, refreshUser } = useAuth();
  const [phone, setPhone] = useState(user?.phone || "");
  const [otpSent, setOtpSent] = useState(false);
  const [code, setCode] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  async function savePhone() {
    setBusy(true);
    setMsg("");
    try {
      await AuthAPI.updatePhone(phone);
      await refreshUser();
      setOtpSent(false);
    } catch (err) {
      setMsg(errorMessage(err, "Could not save phone number."));
    } finally {
      setBusy(false);
    }
  }

  async function sendOtp() {
    setBusy(true);
    setMsg("");
    try {
      await AuthAPI.requestPhoneOtp();
      setOtpSent(true);
    } catch (err) {
      setMsg(errorMessage(err, "Could not send code."));
    } finally {
      setBusy(false);
    }
  }

  async function verify() {
    setBusy(true);
    setMsg("");
    try {
      await AuthAPI.verifyPhoneOtp(code);
      await refreshUser();
      setOtpSent(false);
      setCode("");
    } catch (err) {
      setMsg(errorMessage(err, "Incorrect code."));
    } finally {
      setBusy(false);
    }
  }

  if (user?.phone_verified) {
    return (
      <div className="panel panel-body-sm" style={{ marginBottom: "var(--space-6)" }}>
        <span className="pill pill-success">✓ Phone verified</span> <span className="field-hint">{user.phone}</span>
      </div>
    );
  }

  return (
    <div className="panel panel-body-sm" style={{ marginBottom: "var(--space-6)" }}>
      <div className="section-label" style={{ marginBottom: "var(--space-2)" }}>Phone verification</div>
      <div className="row-sm" style={{ flexWrap: "wrap" }}>
        <input className="field-input" style={{ maxWidth: 200 }} placeholder="+91XXXXXXXXXX" value={phone} onChange={(e) => setPhone(e.target.value)} />
        {phone !== user?.phone && <button className="btn btn-sm" disabled={busy || !phone} onClick={savePhone}>Save number</button>}
        {phone && phone === user?.phone && !otpSent && <button className="btn btn-sm btn-primary" disabled={busy} onClick={sendOtp}>Send code</button>}
      </div>
      {otpSent && (
        <div className="row-sm" style={{ marginTop: "var(--space-3)" }}>
          <input className="field-input" style={{ maxWidth: 140 }} maxLength={6} placeholder="6-digit code" value={code} onChange={(e) => setCode(e.target.value)} />
          <button className="btn btn-sm btn-primary" disabled={busy || code.length !== 6} onClick={verify}>Verify</button>
        </div>
      )}
      {msg && <div className="field-hint" style={{ marginTop: "var(--space-2)" }}>{msg}</div>}
    </div>
  );
}

function ReferralPanel({ user }) {
  const [copied, setCopied] = useState(false);
  if (!user?.referral_code) return null;
  const link = `${window.location.origin}/register?ref=${user.referral_code}`;
  return (
    <div className="panel panel-body-sm" style={{ marginBottom: "var(--space-6)" }}>
      <div className="section-label" style={{ marginBottom: "var(--space-2)" }}>Invite friends</div>
      <div className="field-hint">Share your link - when someone you refer gets their profile approved, you get 7 days of Gold free.</div>
      <div className="row-sm" style={{ marginTop: "var(--space-3)" }}>
        <input className="field-input" style={{ flex: 1 }} readOnly value={link} onClick={(e) => e.target.select()} />
        <button className="btn btn-sm" onClick={() => { navigator.clipboard?.writeText(link); setCopied(true); setTimeout(() => setCopied(false), 2000); }}>
          {copied ? "Copied!" : "Copy"}
        </button>
      </div>
    </div>
  );
}

function DeleteAccountPanel() {
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [password, setPassword] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  async function doDelete() {
    setBusy(true);
    setErr("");
    try {
      await AuthAPI.deleteAccount(password);
      logout();
      navigate("/");
    } catch (e) {
      setErr(errorMessage(e, "Could not delete account."));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="panel panel-body-sm" style={{ marginTop: "var(--space-9)", borderColor: "var(--danger)" }}>
      <div className="section-label" style={{ color: "var(--danger)" }}>Danger zone</div>
      {!open ? (
        <button className="btn btn-sm btn-danger" onClick={() => setOpen(true)}>Delete my account</button>
      ) : (
        <div className="stack-sm" style={{ marginTop: "var(--space-3)" }}>
          <div className="field-hint">
            This permanently deletes your profile, photos, messages, and matches. This cannot be undone.
          </div>
          <input
            className="field-input" type="password" placeholder="Confirm your password"
            value={password} onChange={(e) => setPassword(e.target.value)}
          />
          <div className="checkbox-row">
            <input id="confirm-delete" type="checkbox" checked={confirmed} onChange={(e) => setConfirmed(e.target.checked)} />
            <label htmlFor="confirm-delete">I understand this is permanent.</label>
          </div>
          {err && <div className="field-hint" style={{ color: "var(--danger)" }}>{err}</div>}
          <div className="row-sm">
            <button className="btn btn-sm btn-danger" disabled={busy || !password || !confirmed} onClick={doDelete}>
              {busy ? "Deleting…" : "Permanently delete my account"}
            </button>
            <button className="btn btn-sm" onClick={() => setOpen(false)}>Cancel</button>
          </div>
        </div>
      )}
    </div>
  );
}

export default function ProfileSetupPage() {
  const { t } = useTranslation();
  const { user, refreshUser } = useAuth();
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [form, setForm] = useState(emptyForm);
  const [existingStatus, setExistingStatus] = useState(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [profileId, setProfileId] = useState(null);
  const [photoBusy, setPhotoBusy] = useState(false);
  const [viewers, setViewers] = useState(null);
  const [verifying, setVerifying] = useState(false);
  const [verifyPickerOpen, setVerifyPickerOpen] = useState(false);

  useEffect(() => {
    ProfileAPI.getMine().then((p) => {
      setProfileId(p.id);
      setExistingStatus(p.status);
      setForm({
        ...emptyForm, ...p,
        pref_marital_status: p.pref_marital_status || [], pref_religion: p.pref_religion || [], pref_caste: p.pref_caste || [],
      });
      ProfileAPI.getViewers().then(setViewers).catch(() => {});
    }).catch(() => {});
  }, []);

  async function requestVerification(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setVerifying(true);
    setError("");
    try {
      const updated = await ProfileAPI.requestVerification(file);
      setForm((f) => ({ ...f, verification_status: updated.verification_status, is_verified: updated.is_verified, verification_document_url: updated.verification_document_url }));
      setVerifyPickerOpen(false);
    } catch (err) {
      setError(errorMessage(err, "Could not request verification."));
    } finally {
      setVerifying(false);
      e.target.value = "";
    }
  }

  const set = (field) => (value) => setForm((f) => ({ ...f, [field]: value }));

  const canSaveStep0 = form.full_name && form.gender && form.date_of_birth;

  async function handleSave(goNext) {
    setError("");
    setSaving(true);
    try {
      const payload = { ...form };
      for (const k of ["height_cm", "weight_kg", "siblings_count", "annual_income", "pref_age_min", "pref_age_max", "pref_height_min_cm", "pref_height_max_cm", "pref_income_min"]) {
        payload[k] = payload[k] === "" || payload[k] === null ? null : Number(payload[k]);
      }
      const saved = await ProfileAPI.save(payload);
      setProfileId(saved.id);
      setExistingStatus(saved.status);
      setSaved(true);
      await refreshUser();
      if (goNext && step < STEPS.length - 1) setStep(step + 1);
    } catch (err) {
      setError(errorMessage(err, "Could not save your profile."));
    } finally {
      setSaving(false);
    }
  }

  async function handlePhotoUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setPhotoBusy(true);
    setError("");
    try {
      const isPrimary = (form.photos || []).length === 0;
      const updated = await ProfileAPI.uploadPhoto(file, isPrimary);
      setForm((f) => ({ ...f, photos: updated.photos }));
    } catch (err) {
      setError(errorMessage(err, "Could not upload photo."));
    } finally {
      setPhotoBusy(false);
      e.target.value = "";
    }
  }

  async function handlePhotoRemove(url) {
    setPhotoBusy(true);
    try {
      const updated = await ProfileAPI.removePhoto(url);
      setForm((f) => ({ ...f, photos: updated.photos }));
    } finally {
      setPhotoBusy(false);
    }
  }

  return (
    <div className="page-content narrow">
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-3)" }}>{t("pages.myProfile")}</h1>
      {existingStatus && (
        <div className="row-sm" style={{ marginBottom: "var(--space-4)", flexWrap: "wrap" }}>
          {existingStatus === "pending" && <span className="pill pill-gold">Pending admin approval</span>}
          {existingStatus === "approved" && <span className="pill pill-success">Live &amp; visible in search</span>}
          {existingStatus === "rejected" && <span className="pill pill-danger">Rejected - edit and resave</span>}

          {form.verification_status === "verified" && <span className="pill pill-success">✓ Verified</span>}
          {form.verification_status === "pending" && <span className="pill pill-gold">Verification pending</span>}
          {(form.verification_status === "none" || form.verification_status === "rejected") && profileId && !verifyPickerOpen && (
            <button className="btn btn-sm" onClick={() => setVerifyPickerOpen(true)}>
              {form.verification_status === "rejected" ? "Re-request verification" : "Get Verified"}
            </button>
          )}
        </div>
      )}
      {verifyPickerOpen && (
        <div className="panel panel-body-sm" style={{ marginBottom: "var(--space-6)" }}>
          <div className="field-hint" style={{ marginBottom: "var(--space-3)" }}>
            Upload a photo of a government ID or a clear selfie for an admin to manually verify your identity.
          </div>
          <input type="file" accept="image/*" onChange={requestVerification} disabled={verifying} />
        </div>
      )}

      <PhoneVerification />
      <NotificationSetup />
      <ReferralPanel user={user} />

      {viewers && (
        <div className="panel panel-body-sm" style={{ marginBottom: "var(--space-6)" }}>
          <div className="section-label" style={{ marginBottom: "var(--space-2)" }}>Profile views</div>
          {viewers.total_viewers === 0 && <div className="field-hint">No one has viewed your profile yet.</div>}
          {viewers.total_viewers > 0 && viewers.viewers === null && (
            <div className="field-hint">{viewers.total_viewers} member(s) viewed your profile. Upgrade to Premium to see who.</div>
          )}
          {viewers.viewers && viewers.viewers.length > 0 && (
            <div className="stack-sm">
              {viewers.viewers.map((v) => (
                <div key={v.profile.id} className="row-sm" style={{ justifyContent: "space-between" }}>
                  <span>{v.profile.full_name}</span>
                  <span className="field-hint">{new Date(v.last_viewed_at).toLocaleDateString()}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      <div className="wizard-steps">
        {STEPS.map((s, i) => (
          <div key={s} className={`wizard-step ${i === step ? "active" : i < step ? "done" : ""}`} onClick={() => setStep(i)} style={{ cursor: "pointer" }}>
            {s}
          </div>
        ))}
      </div>

      <div className="panel panel-body">
        {step === 0 && (
          <div className="stack-md">
            <div className="form-grid">
              <TextField label="Full name" value={form.full_name} onChange={set("full_name")} />
              <SelectField label="Gender" value={form.gender} onChange={set("gender")} options={[{ value: "male", label: "Male" }, { value: "female", label: "Female" }]} />
              <TextField label="Date of birth" type="date" value={form.date_of_birth} onChange={set("date_of_birth")} />
              <TextField label="Height (cm)" type="number" value={form.height_cm} onChange={set("height_cm")} />
              <TextField label="Weight (kg)" type="number" value={form.weight_kg} onChange={set("weight_kg")} />
              <SelectField label="Marital status" value={form.marital_status} onChange={set("marital_status")} options={MARITAL_STATUSES} />
              <SelectField label="Mother tongue" value={form.mother_tongue} onChange={set("mother_tongue")} options={asOptions(MOTHER_TONGUES)} />
              <SelectField label="Religion" value={form.religion} onChange={set("religion")} options={asOptions(RELIGIONS)} />
              <TextField label="Caste" value={form.caste} onChange={set("caste")} hint="e.g. Reddy, Kamma, Brahmin" />
              <TextField label="Sub-caste" value={form.sub_caste} onChange={set("sub_caste")} />
              <SelectField label="Physical status" value={form.physical_status} onChange={set("physical_status")} options={PHYSICAL_STATUSES} />
              <SelectField label="Profile created by" value={form.profile_created_by} onChange={set("profile_created_by")} options={PROFILE_CREATED_BY} />
              <TextField label="Country" value={form.country} onChange={set("country")} />
              <SelectField label="State" value={form.state} onChange={set("state")} options={[{ value: "", label: "Select a state" }, ...asOptions(INDIAN_STATES)]} />
              <TextField label="City" value={form.city} onChange={set("city")} />
            </div>
            <div className="field-group">
              <label className="field-label">About me</label>
              <textarea className="field-textarea" rows={4} value={form.about_me || ""} onChange={(e) => set("about_me")(e.target.value)} />
            </div>
          </div>
        )}

        {step === 1 && (
          <div className="form-grid">
            <TextField label="Father's name" value={form.father_name} onChange={set("father_name")} />
            <TextField label="Father's occupation" value={form.father_occupation} onChange={set("father_occupation")} />
            <TextField label="Mother's name" value={form.mother_name} onChange={set("mother_name")} />
            <TextField label="Mother's occupation" value={form.mother_occupation} onChange={set("mother_occupation")} />
            <TextField label="Number of siblings" type="number" value={form.siblings_count} onChange={set("siblings_count")} />
            <SelectField label="Family type" value={form.family_type} onChange={set("family_type")} options={FAMILY_TYPES} />
            <SelectField label="Family status" value={form.family_status} onChange={set("family_status")} options={FAMILY_STATUSES} />
            <TextField label="Native place" value={form.native_place} onChange={set("native_place")} />
          </div>
        )}

        {step === 2 && (
          <div className="form-grid">
            <TextField label="Highest education" value={form.highest_education} onChange={set("highest_education")} hint="e.g. B.Tech, M.S., MBBS" />
            <TextField label="Education detail" value={form.education_detail} onChange={set("education_detail")} hint="College / university" />
            <TextField label="Occupation" value={form.occupation} onChange={set("occupation")} />
            <TextField label="Occupation detail" value={form.occupation_detail} onChange={set("occupation_detail")} hint="Company / role" />
            <SelectField label="Employed in" value={form.employed_in} onChange={set("employed_in")} options={EMPLOYED_IN} />
            <TextField label="Annual income (INR)" type="number" value={form.annual_income} onChange={set("annual_income")} />
          </div>
        )}

        {step === 3 && (
          <div className="form-grid">
            <TextField label="Birth time" value={form.birth_time} onChange={set("birth_time")} hint="e.g. 14:35" />
            <TextField label="Birth place" value={form.birth_place} onChange={set("birth_place")} />
            <TextField label="Star / Nakshatra" value={form.star_nakshatra} onChange={set("star_nakshatra")} />
            <TextField label="Raasi / Moon sign" value={form.raasi_moon_sign} onChange={set("raasi_moon_sign")} />
            <TextField label="Gothram" value={form.gothram} onChange={set("gothram")} />
            <SelectField label="Dosham" value={form.dosham} onChange={set("dosham")} options={DOSHAM_OPTIONS} />
          </div>
        )}

        {step === 4 && (
          <div className="stack-md">
            <div className="form-grid">
              <TextField label="Partner age min" type="number" value={form.pref_age_min} onChange={set("pref_age_min")} />
              <TextField label="Partner age max" type="number" value={form.pref_age_max} onChange={set("pref_age_max")} />
              <TextField label="Partner height min (cm)" type="number" value={form.pref_height_min_cm} onChange={set("pref_height_min_cm")} />
              <TextField label="Partner height max (cm)" type="number" value={form.pref_height_max_cm} onChange={set("pref_height_max_cm")} />
              <TextField label="Preferred education" value={form.pref_education} onChange={set("pref_education")} />
              <TextField label="Preferred occupation" value={form.pref_occupation} onChange={set("pref_occupation")} />
              <TextField label="Minimum income (INR)" type="number" value={form.pref_income_min} onChange={set("pref_income_min")} />
              <TextField label="Preferred location" value={form.pref_location} onChange={set("pref_location")} />
            </div>
            <MultiTagField label="Preferred marital status" values={form.pref_marital_status} onChange={set("pref_marital_status")} placeholder="e.g. never_married" />
            <MultiTagField label="Preferred religion" values={form.pref_religion} onChange={set("pref_religion")} placeholder="e.g. Hindu" />
            <MultiTagField label="Preferred caste" values={form.pref_caste} onChange={set("pref_caste")} placeholder="e.g. Kamma" />
          </div>
        )}

        {step === 5 && (
          <div className="stack-md">
            {!profileId && <div className="empty-state">Save your basic details first (step 1), then come back to add photos.</div>}
            {profileId && (
              <>
                <SelectField label="Who can see my photos" value={form.photo_privacy} onChange={set("photo_privacy")} options={[
                  { value: "all_members", label: "All members" }, { value: "connections_only", label: "Only accepted connections" },
                ]} />
                <SelectField label="Who can see my phone number" value={form.contact_visible} onChange={set("contact_visible")} options={[
                  { value: "all_members", label: "All members" }, { value: "connections_only", label: "Only accepted connections" },
                  { value: "premium_only", label: "Only premium members" },
                ]} />
                <div className="checkbox-row" style={{ marginTop: "var(--space-3)" }}>
                  <input id="is-hidden" type="checkbox" checked={!!form.is_hidden} onChange={(e) => set("is_hidden")(e.target.checked)} />
                  <label htmlFor="is-hidden">Pause my profile - hide me from search entirely</label>
                </div>
                <div className="row-sm" style={{ flexWrap: "wrap" }}>
                  {(form.photos || []).map((p) => (
                    <div key={p.url} style={{ position: "relative" }}>
                      <img src={p.url} alt="" style={{ width: 120, height: 150, objectFit: "cover", borderRadius: "var(--radius-sm)", border: p.is_primary ? "3px solid var(--gold-500)" : "1px solid var(--border)" }} />
                      <button type="button" className="btn btn-sm btn-danger" style={{ position: "absolute", top: 4, right: 4, padding: "2px 8px" }} onClick={() => handlePhotoRemove(p.url)}>✕</button>
                      {p.is_primary && <span className="pill pill-gold" style={{ position: "absolute", bottom: 4, left: 4 }}>Primary</span>}
                    </div>
                  ))}
                </div>
                <div>
                  <input type="file" accept="image/*" onChange={handlePhotoUpload} disabled={photoBusy} />
                  <div className="field-hint">JPG, PNG, or WEBP, up to 8MB. First photo becomes your primary photo automatically.</div>
                </div>
              </>
            )}
          </div>
        )}
      </div>

      {error && <div className="diagnostic-callout" style={{ marginTop: "var(--space-6)" }}>{error}</div>}
      {saved && !error && <div className="success-callout" style={{ marginTop: "var(--space-6)" }}>Saved.</div>}

      <div className="row-sm" style={{ marginTop: "var(--space-7)", justifyContent: "space-between" }}>
        <button className="btn" disabled={step === 0} onClick={() => setStep(step - 1)}>Back</button>
        <div className="row-sm">
          <button className="btn" disabled={saving || !canSaveStep0} onClick={() => handleSave(false)}>Save</button>
          {step < STEPS.length - 1 ? (
            <button className="btn btn-primary" disabled={saving || !canSaveStep0} onClick={() => handleSave(true)}>Save &amp; continue</button>
          ) : (
            <button className="btn btn-gold" disabled={saving} onClick={() => navigate("/search")}>Done - start searching</button>
          )}
        </div>
      </div>

      <DeleteAccountPanel />
    </div>
  );
}
