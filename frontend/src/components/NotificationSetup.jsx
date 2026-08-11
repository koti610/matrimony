import React, { useEffect, useState } from "react";
import { PushAPI } from "../api/client.js";

function urlBase64ToUint8Array(base64url) {
  const padding = "=".repeat((4 - (base64url.length % 4)) % 4);
  const base64 = (base64url + padding).replace(/-/g, "+").replace(/_/g, "/");
  const raw = window.atob(base64);
  return Uint8Array.from([...raw].map((c) => c.charCodeAt(0)));
}

export default function NotificationSetup() {
  const [supported, setSupported] = useState(true);
  const [subscribed, setSubscribed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    if (!("serviceWorker" in navigator) || !("PushManager" in window)) {
      setSupported(false);
      return;
    }
    navigator.serviceWorker.ready.then((reg) => reg.pushManager.getSubscription()).then((sub) => setSubscribed(!!sub));
  }, []);

  async function enable() {
    setBusy(true);
    setMsg("");
    try {
      const permission = await Notification.requestPermission();
      if (permission !== "granted") {
        setMsg("Notifications permission was not granted.");
        return;
      }
      const { public_key } = await PushAPI.getVapidKey();
      const reg = await navigator.serviceWorker.ready;
      const sub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(public_key),
      });
      const json = sub.toJSON();
      await PushAPI.subscribe({ endpoint: json.endpoint, p256dh_key: json.keys.p256dh, auth_key: json.keys.auth });
      setSubscribed(true);
    } catch (err) {
      setMsg("Could not enable notifications: " + (err?.message || "unknown error"));
    } finally {
      setBusy(false);
    }
  }

  async function disable() {
    setBusy(true);
    try {
      const reg = await navigator.serviceWorker.ready;
      const sub = await reg.pushManager.getSubscription();
      if (sub) {
        await PushAPI.unsubscribe(sub.endpoint);
        await sub.unsubscribe();
      }
      setSubscribed(false);
    } finally {
      setBusy(false);
    }
  }

  if (!supported) return null;

  return (
    <div className="panel panel-body-sm" style={{ marginBottom: "var(--space-6)" }}>
      <div className="section-label" style={{ marginBottom: "var(--space-2)" }}>Push notifications</div>
      {subscribed ? (
        <div className="row-sm" style={{ justifyContent: "space-between" }}>
          <span className="pill pill-success">✓ Enabled on this device</span>
          <button className="btn btn-sm" disabled={busy} onClick={disable}>Turn off</button>
        </div>
      ) : (
        <div className="row-sm" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
          <span className="field-hint">Get notified about new interests and messages, even when the tab is closed.</span>
          <button className="btn btn-sm btn-primary" disabled={busy} onClick={enable}>Enable notifications</button>
        </div>
      )}
      {msg && <div className="field-hint" style={{ marginTop: "var(--space-2)" }}>{msg}</div>}
    </div>
  );
}
