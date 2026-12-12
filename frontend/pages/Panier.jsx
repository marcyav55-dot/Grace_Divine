import { useState } from "react";
import { Link } from "react-router-dom";
import { useCart } from "../context/CartContext";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { WHATSAPP_NUMBER } from "../data/siteData";

export default function Panier() {
  const { items, removeItem, updateQty, clearCart, total } = useCart();
  const { user, loading: authLoading } = useAuth();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [createdOrder, setCreatedOrder] = useState(null);

  const submitOrder = async () => {
    if (!user || !items.length || submitting) return;
    setSubmitting(true);
    setError("");
    try {
      const order = await api.createOrder(
        items.map((item) => ({ product: item.id, quantity: item.qty }))
      );
      setCreatedOrder(order);
      clearCart();
    } catch (err) {
      setError(err.message || "Impossible d'enregistrer la commande.");
    } finally {
      setSubmitting(false);
    }
  };

  const whatsappMessage = createdOrder
    ? `Bonjour, je souhaite confirmer la commande #${createdOrder.id}. Total confirmé : ${createdOrder.total_price} $.`
    : `Bonjour, je souhaite des informations sur ces produits : ${items.map((item) => `${item.name} x${item.qty}`).join(", ")}. Le montant affiché est une estimation à confirmer.`;
  const whatsappUrl = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(whatsappMessage)}`;

  if (createdOrder) {
    return (
      <div style={{ marginTop: 110, minHeight: "60vh", padding: 40, textAlign: "center", background: "var(--bg-light)" }}>
        <h1 style={{ color: "var(--text-primary)" }}>Commande enregistrée</h1>
        <p>Votre commande <strong>#{createdOrder.id}</strong> a été créée.</p>
        <p>Montant calculé par le serveur : <strong>{Number(createdOrder.total_price).toFixed(2)} $</strong></p>
        <p>Statut : {createdOrder.status}</p>
        <a href={whatsappUrl} target="_blank" rel="noopener noreferrer">Contacter Grâce Divine sur WhatsApp</a>
        <div style={{ marginTop: 24 }}><Link to="/boutique">Retour à la boutique</Link></div>
      </div>
    );
  }

  return (
    <div style={{ marginTop: 110, minHeight: "60vh" }}>
      <div style={{ background: "linear-gradient(135deg, #0a1e50, #1d4ed8)", padding: "60px 24px", textAlign: "center" }}>
        <h1 style={{ color: "#fff", fontSize: "clamp(1.8rem, 4vw, 2.6rem)", fontWeight: 900, margin: 0 }}>Mon Panier</h1>
        <p style={{ color: "#cbd5e1", marginTop: 12, fontSize: 15 }}>
          {items.length === 0 ? "Votre panier est vide" : `${items.length} article(s)`}
        </p>
      </div>

      <section style={{ padding: "40px 24px", background: "var(--bg-light)" }}>
        <div style={{ maxWidth: 700, margin: "0 auto" }}>
          {items.length === 0 ? (
            <div style={{ textAlign: "center", padding: 40 }}>
              <div style={{ fontSize: 48, marginBottom: 16 }}>🛒</div>
              <p style={{ color: "var(--text-secondary)" }}>Ajoutez des produits depuis la boutique pour commencer.</p>
              <Link to="/boutique">Voir la boutique</Link>
            </div>
          ) : (
            <>
              <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
                {items.map((item) => (
                  <div key={item.id} style={{
                    background: "var(--bg-white)", borderRadius: 12, padding: 20,
                    display: "flex", justifyContent: "space-between", alignItems: "center",
                    gap: 16, boxShadow: "0 4px 20px rgba(0,0,0,0.06)",
                  }}>
                    <div>
                      <div style={{ fontWeight: 700, color: "var(--text-primary)" }}>{item.name}</div>
                      <div style={{ fontSize: 13, color: "var(--text-secondary)" }}>
                        {Number(item.price).toLocaleString()} $ / unité (estimation locale)
                      </div>
                    </div>
                    <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                      <button onClick={() => updateQty(item.id, item.qty - 1)} style={qtyBtnStyle} aria-label="Diminuer">−</button>
                      <span style={{ minWidth: 20, textAlign: "center", color: "var(--text-primary)" }}>{item.qty}</span>
                      <button onClick={() => updateQty(item.id, item.qty + 1)} style={qtyBtnStyle} aria-label="Augmenter">+</button>
                      <button onClick={() => removeItem(item.id)} style={{ ...qtyBtnStyle, marginLeft: 10, color: "#dc2626" }} aria-label="Supprimer">✕</button>
                    </div>
                  </div>
                ))}
              </div>

              <div style={{
                marginTop: 24, padding: 20, background: "var(--bg-white)", borderRadius: 12,
                display: "flex", justifyContent: "space-between", alignItems: "center",
                boxShadow: "0 4px 20px rgba(0,0,0,0.06)",
              }}>
                <span style={{ fontWeight: 800, fontSize: 18, color: "var(--text-primary)" }}>Estimation</span>
                <span style={{ fontWeight: 900, fontSize: 20, color: "#f59e0b" }}>{total.toLocaleString()} $</span>
              </div>
              <p style={{ color: "var(--text-secondary)", fontSize: 12 }}>
                Le montant définitif est recalculé à partir du catalogue par le serveur lors de l'enregistrement.
              </p>

              {error && <p role="alert" style={{ color: "#dc2626" }}>{error}</p>}
              {authLoading ? (
                <p>Vérification de votre session...</p>
              ) : user ? (
                <button onClick={submitOrder} disabled={submitting} style={primaryBtnStyle}>
                  {submitting ? "Enregistrement..." : "Enregistrer la commande"}
                </button>
              ) : (
                <p>Pour enregistrer une commande, <Link to="/login">connectez-vous à votre compte</Link>.</p>
              )}

              <div style={{ marginTop: 14, display: "flex", gap: 12, flexWrap: "wrap" }}>
                <a href={whatsappUrl} target="_blank" rel="noopener noreferrer" style={whatsappBtnStyle}>
                  Demande d'information via WhatsApp
                </a>
                <button onClick={clearCart} style={clearBtnStyle}>Vider le panier</button>
              </div>
            </>
          )}
        </div>
      </section>
    </div>
  );
}

const qtyBtnStyle = {
  width: 32, height: 32, borderRadius: "50%", border: "1px solid #e2e8f0",
  background: "#fff", cursor: "pointer", fontSize: 16, fontWeight: 700,
};
const primaryBtnStyle = {
  width: "100%", background: "linear-gradient(135deg, #1d4ed8, #1e3a8a)",
  color: "#fff", border: 0, borderRadius: 8, padding: "16px 24px",
  fontWeight: 800, fontSize: 15, cursor: "pointer",
};
const whatsappBtnStyle = {
  flex: 1, minWidth: 200, textAlign: "center", textDecoration: "none",
  background: "linear-gradient(135deg, #25D366, #128C7E)", color: "#fff",
  padding: "16px 24px", borderRadius: 8, fontWeight: 800, fontSize: 14,
};
const clearBtnStyle = {
  background: "transparent", border: "2px solid #dc2626", color: "#dc2626",
  padding: "16px 24px", borderRadius: 8, fontWeight: 700, fontSize: 14, cursor: "pointer",
};
