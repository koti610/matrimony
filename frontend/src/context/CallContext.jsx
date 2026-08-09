import React, { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { useAuth } from "./AuthContext.jsx";

const CallContext = createContext(null);

// STUN only - no TURN server configured, so calls work directly between
// peers that can reach each other (same network / localhost demo use).
// A production deployment behind real NATs needs a TURN server added here.
const ICE_SERVERS = [{ urls: "stun:stun.l.google.com:19302" }];

export function CallProvider({ children }) {
  const { user } = useAuth();
  const wsRef = useRef(null);
  const pcRef = useRef(null);
  const localStreamRef = useRef(null);

  const [callState, setCallState] = useState("idle"); // idle | calling | incoming | active
  const [peerProfileId, setPeerProfileId] = useState(null);
  const [callType, setCallType] = useState("video");
  const [error, setError] = useState("");
  const [localStream, setLocalStream] = useState(null);
  const [remoteStream, setRemoteStream] = useState(null);

  const reset = useCallback(() => {
    pcRef.current?.close();
    pcRef.current = null;
    localStreamRef.current?.getTracks().forEach((t) => t.stop());
    localStreamRef.current = null;
    setLocalStream(null);
    setRemoteStream(null);
    setCallState("idle");
    setPeerProfileId(null);
  }, []);

  const send = useCallback((msg) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) wsRef.current.send(JSON.stringify(msg));
  }, []);

  useEffect(() => {
    if (!user) {
      wsRef.current?.close();
      return;
    }
    const token = localStorage.getItem("matrimony_token");
    const proto = window.location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${window.location.host}/ws/calls?token=${encodeURIComponent(token)}`);
    wsRef.current = ws;

    ws.onmessage = async (event) => {
      const msg = JSON.parse(event.data);

      if (msg.type === "error") {
        setError(msg.message);
        return;
      }

      if (msg.type === "call_offer") {
        setPeerProfileId(msg.from_profile_id);
        setCallType(msg.call_type || "video");
        setCallState("incoming");
        pcRef.current = createPeerConnection(msg.from_profile_id);
        await pcRef.current.setRemoteDescription(msg.sdp);
        pcRef.current._pendingOffer = true;
      } else if (msg.type === "call_answer") {
        if (pcRef.current) await pcRef.current.setRemoteDescription(msg.sdp);
        setCallState("active");
      } else if (msg.type === "ice_candidate") {
        if (pcRef.current && msg.candidate) {
          try { await pcRef.current.addIceCandidate(msg.candidate); } catch { /* ignore stray candidates */ }
        }
      } else if (msg.type === "call_end" || msg.type === "call_reject") {
        reset();
      }
    };

    return () => ws.close();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  function createPeerConnection(remoteProfileId) {
    const pc = new RTCPeerConnection({ iceServers: ICE_SERVERS });
    pc.onicecandidate = (e) => {
      if (e.candidate) send({ type: "ice_candidate", to_profile_id: remoteProfileId, candidate: e.candidate });
    };
    pc.ontrack = (e) => setRemoteStream(e.streams[0]);
    return pc;
  }

  async function startCall(toProfileId, type = "video") {
    setError("");
    if (!user?.is_premium) {
      setError("Audio & video calling is a paid membership feature - upgrade to start calling.");
      return;
    }
    setPeerProfileId(toProfileId);
    setCallType(type);
    setCallState("calling");
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: type === "video" });
    localStreamRef.current = stream;
    setLocalStream(stream);
    const pc = createPeerConnection(toProfileId);
    stream.getTracks().forEach((t) => pc.addTrack(t, stream));
    pcRef.current = pc;
    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);
    send({ type: "call_offer", to_profile_id: toProfileId, sdp: offer, call_type: type });
  }

  async function acceptCall() {
    const pc = pcRef.current;
    if (!pc) return;
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: callType === "video" });
    localStreamRef.current = stream;
    setLocalStream(stream);
    stream.getTracks().forEach((t) => pc.addTrack(t, stream));
    const answer = await pc.createAnswer();
    await pc.setLocalDescription(answer);
    send({ type: "call_answer", to_profile_id: peerProfileId, sdp: answer });
    setCallState("active");
  }

  function rejectCall() {
    send({ type: "call_reject", to_profile_id: peerProfileId });
    reset();
  }

  function endCall() {
    if (peerProfileId) send({ type: "call_end", to_profile_id: peerProfileId });
    reset();
  }

  return (
    <CallContext.Provider value={{ callState, peerProfileId, callType, error, localStream, remoteStream, startCall, acceptCall, rejectCall, endCall }}>
      {children}
    </CallContext.Provider>
  );
}

export function useCall() {
  return useContext(CallContext);
}
