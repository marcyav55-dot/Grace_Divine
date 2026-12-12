import { useEffect, useState } from "react";
import { api } from "../services/api";

function urlBase64ToUint8Array(base64String) {
  const padding = "=".repeat((4 - (base64String.length % 4)) % 4);
  const base64 = (base64String + padding).replace(/-/g, "+").replace(/_/g, "/");
  const rawData = window.atob(base64);
  return Uint8Array.from([...rawData].map((character) => character.charCodeAt(0)));
}

function getInitialStatus() {
  if (
    typeof window === "undefined" ||
    !("serviceWorker" in navigator) ||
    !("PushManager" in window) ||
    typeof Notification === "undefined"
  ) return "unsupported";
  if (Notification.permission === "denied") return "denied";
  if (Notification.permission === "granted") return "syncing";
  return "idle";
}

async function saveSubscription(subscription) {
  const raw = subscription.toJSON();
  if (!raw.endpoint || !raw.keys?.p256dh || !raw.keys?.auth) {
    throw new Error("Abonnement push incomplet.");
  }
  await api.post("/api/content/push-subscriptions/", {
    endpoint: raw.endpoint,
    p256dh: raw.keys.p256dh,
    auth: raw.keys.auth,
  });
}

export default function NotificationOptIn() {
  const [status, setStatus] = useState(getInitialStatus);

  useEffect(() => {
    if (status !== "syncing") return undefined;
    let active = true;
    navigator.serviceWorker.ready
      .then((registration) => registration.pushManager.getSubscription())
      .then(async (subscription) => {
        if (!subscription) {
          if (active) setStatus("idle");
          return;
        }
        await saveSubscription(subscription);
        if (active) setStatus("subscribed");
      })
      .catch(() => {
        if (active) setStatus("idle");
      });
    return () => { active = false; };
  }, [status]);

  const handleSubscribe = async () => {
    setStatus("asking");
    try {
      const permission = await Notification.requestPermission();
      if (permission !== "granted") {
        setStatus(permission === "denied" ? "denied" : "idle");
        return;
      }

      const pushConfig = await api.get("/api/content/push-config/");
      const registration = await navigator.serviceWorker.ready;
      const subscription = await registration.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(pushConfig.vapid_public_key),
      });
      await saveSubscription(subscription);
      setStatus("subscribed");
    } catch (error) {
      console.error("Erreur abonnement notifications:", error);
      setStatus("idle");
    }
  };

  if (["unsupported", "subscribed", "syncing", "denied"].includes(status)) return null;

  return (
    <div style={{
      position: "fixed", bottom: 16, left: 16, right: 16, zIndex: 999,
      maxWidth: 420, margin: "0 auto", background: "#0a1e50", color: "#fff",
      borderRadius: 12, padding: "16px 20px",
      boxShadow: "0 8px 30px rgba(0,0,0,0.3)",
      display: "flex", alignItems: "center", gap: 12,
    }}>
      <span style={{ fontSize: 24 }}>🔔</span>
      <div style={{ flex: 1 }}>
        <p style={{ margin: 0, fontSize: 14, fontWeight: 700 }}>Restez informé</p>
        <p style={{ margin: 0, fontSize: 12, color: "#94a3b8" }}>
          Activez les notifications pour être averti des nouveaux articles.
        </p>
      </div>
      <button
        onClick={handleSubscribe}
        disabled={status === "asking"}
        style={{
          background: "#f59e0b", color: "#fff", border: "none",
          borderRadius: 8, padding: "8px 16px", fontWeight: 700,
          fontSize: 13, cursor: "pointer", whiteSpace: "nowrap",
        }}
      >
        {status === "asking" ? "..." : "Activer"}
      </button>
    </div>
  );
}
