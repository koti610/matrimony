import React, { useEffect, useRef } from "react";
import { useCall } from "../context/CallContext.jsx";

export default function CallModal() {
  const { callState, callType, error, localStream, remoteStream, acceptCall, rejectCall, endCall } = useCall();
  const localRef = useRef(null);
  const remoteRef = useRef(null);

  useEffect(() => { if (localRef.current) localRef.current.srcObject = localStream || null; }, [localStream]);
  useEffect(() => { if (remoteRef.current) remoteRef.current.srcObject = remoteStream || null; }, [remoteStream]);

  if (callState === "idle") return null;

  return (
    <div style={{
      position: "fixed", inset: 0, background: "rgba(43,28,20,0.75)", zIndex: 100,
      display: "flex", alignItems: "center", justifyContent: "center", padding: "var(--space-6)",
    }}>
      <div className="panel panel-body" style={{ width: 420, maxWidth: "100%", textAlign: "center" }}>
        {callState === "incoming" && (
          <>
            <div className="eyebrow">Incoming {callType} call</div>
            <h2 style={{ marginTop: "var(--space-3)" }}>Someone is calling you</h2>
            <div className="row-sm" style={{ justifyContent: "center", marginTop: "var(--space-7)" }}>
              <button className="btn btn-primary" onClick={acceptCall}>Accept</button>
              <button className="btn btn-danger" onClick={rejectCall}>Decline</button>
            </div>
          </>
        )}

        {callState === "calling" && (
          <>
            <div className="eyebrow">Calling…</div>
            <h2 style={{ marginTop: "var(--space-3)" }}>Waiting for them to answer</h2>
            <button className="btn btn-danger" style={{ marginTop: "var(--space-7)" }} onClick={endCall}>Cancel</button>
          </>
        )}

        {callState === "active" && (
          <>
            <div className="row-sm" style={{ justifyContent: "center", gap: "var(--space-4)" }}>
              {callType === "video" ? (
                <>
                  <video ref={remoteRef} autoPlay playsInline style={{ width: "100%", maxHeight: 260, borderRadius: "var(--radius)", background: "#000" }} />
                  <video ref={localRef} autoPlay playsInline muted style={{ position: "absolute", width: 90, bottom: 90, right: 40, borderRadius: "var(--radius-sm)", border: "2px solid #fff" }} />
                </>
              ) : (
                <>
                  <div className="eyebrow">Audio call in progress</div>
                  <audio ref={remoteRef} autoPlay />
                </>
              )}
            </div>
            <button className="btn btn-danger" style={{ marginTop: "var(--space-6)" }} onClick={endCall}>End call</button>
          </>
        )}

        {error && <div className="diagnostic-callout" style={{ marginTop: "var(--space-5)" }}>{error}</div>}
      </div>
    </div>
  );
}
