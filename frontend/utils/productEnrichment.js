// Les données commerciales doivent provenir de l'API, jamais être simulées.
export const BADGES = {};

export function enrichProduct(product) {
  return product;
}

export function enrichProducts(products) {
  return Array.isArray(products) ? products.map(enrichProduct) : [];
}
