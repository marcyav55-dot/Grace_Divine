import { createContext, useContext, useEffect, useMemo, useState } from "react";

const CartContext = createContext(null);

function readCart() {
  try {
    const saved = JSON.parse(localStorage.getItem("gd_cart") || "[]");
    if (!Array.isArray(saved)) return [];
    return saved
      .filter((item) => Number.isInteger(Number(item.id)) && Number(item.id) > 0)
      .map((item) => ({
        id: Number(item.id),
        name: String(item.name || "Produit"),
        price: Number.isFinite(Number(item.price)) ? Number(item.price) : 0,
        qty: Math.min(100, Math.max(1, Math.floor(Number(item.qty) || 1))),
      }));
  } catch {
    return [];
  }
}

export function CartProvider({ children }) {
  const [items, setItems] = useState(readCart);

  useEffect(() => {
    try {
      localStorage.setItem("gd_cart", JSON.stringify(items));
    } catch {
      // Le panier reste disponible en mémoire si le stockage est désactivé.
    }
  }, [items]);

  const addItem = (product) => {
    const id = Number(product?.id);
    if (!Number.isInteger(id) || id <= 0) return;
    setItems((previous) => {
      const existing = previous.find((item) => item.id === id);
      if (existing) {
        return previous.map((item) =>
          item.id === id ? { ...item, qty: Math.min(100, item.qty + 1) } : item
        );
      }
      return [...previous, {
        id,
        name: String(product.name || "Produit"),
        price: Number.isFinite(Number(product.price)) ? Number(product.price) : 0,
        qty: 1,
      }];
    });
  };

  const removeItem = (id) => setItems((previous) => previous.filter((item) => item.id !== Number(id)));

  const updateQty = (id, qty) => {
    const quantity = Math.floor(Number(qty));
    if (!Number.isFinite(quantity) || quantity < 1) return removeItem(id);
    setItems((previous) => previous.map((item) =>
      item.id === Number(id) ? { ...item, qty: Math.min(100, quantity) } : item
    ));
  };

  const clearCart = () => setItems([]);
  const total = useMemo(
    () => items.reduce((sum, item) => sum + item.price * item.qty, 0),
    [items]
  );
  const count = useMemo(
    () => items.reduce((sum, item) => sum + item.qty, 0),
    [items]
  );

  return (
    <CartContext.Provider value={{ items, addItem, removeItem, updateQty, clearCart, total, count }}>
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  const context = useContext(CartContext);
  if (!context) throw new Error("useCart doit être utilisé dans CartProvider.");
  return context;
}
