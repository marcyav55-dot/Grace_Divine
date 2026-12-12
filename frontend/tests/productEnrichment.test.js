import test from "node:test";
import assert from "node:assert/strict";

import { enrichProduct, enrichProducts, BADGES } from "../utils/productEnrichment.js";

test("product enrichment preserves real API values without inventing commercial data", () => {
  const product = {
    id: 7,
    name: "Clavier",
    price: "20.00",
    category: { slug: "informatique", name: "Informatique" },
  };
  assert.deepEqual(enrichProduct(product), product);
  assert.deepEqual(BADGES, {});
});

test("product list enrichment safely handles non-array API payloads", () => {
  assert.deepEqual(enrichProducts([]), []);
  assert.deepEqual(enrichProducts(null), []);
});
