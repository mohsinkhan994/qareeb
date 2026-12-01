import { useQuery } from "@tanstack/react-query";

import { ApiError } from "../../../shared/api/client";
import { getShopperContext, searchProducts } from "../api/product-finder";

export function useProductFinder(store: string, aisle: string | null, query: string) {
  const context = useQuery({
    queryKey: ["shopper-context", store, aisle],
    queryFn: ({ signal }) => getShopperContext(store, aisle, signal),
    staleTime: 60_000,
    retry: (count, error) => count < 1 && !(error instanceof ApiError && error.status < 500),
  });

  const search = useQuery({
    queryKey: ["product-search", store, aisle, query],
    queryFn: ({ signal }) => searchProducts(store, aisle, query, signal),
    enabled: context.isSuccess && !!query,
    retry: false,
  });

  return { context, search };
}
