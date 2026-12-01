import type { components } from "@qareeb/shared/api";

import { getJson } from "../../../shared/api/client";

export type ShopperContext = components["schemas"]["ShopperContext"];
export type ProductMatch = components["schemas"]["ProductMatch"];

export function getShopperContext(store: string, aisle: string | null, signal: AbortSignal) {
  const path = `/stores/${encodeURIComponent(store)}/context`;
  const params = new URLSearchParams();
  if (aisle) params.set("aisle", aisle);
  return getJson<ShopperContext>(params.size ? `${path}?${params}` : path, signal);
}

export function searchProducts(
  store: string,
  aisle: string | null,
  query: string,
  signal: AbortSignal,
) {
  const params = new URLSearchParams({ q: query });
  if (aisle) params.set("aisle", aisle);
  return getJson<ProductMatch[]>(
    `/stores/${encodeURIComponent(store)}/products/search?${params}`,
    signal,
  );
}
