import { useState } from "react";
import type { FormEvent } from "react";
import { useTranslation } from "react-i18next";

import { ApiError } from "../../../shared/api/client";
import { useProductFinder } from "../model/useProductFinder";
import { ProductResults } from "./ProductResults";

interface ProductFinderProps {
  store: string;
  aisle: string | null;
}

export function ProductFinder({ store, aisle }: ProductFinderProps) {
  const { t, i18n } = useTranslation();
  const [query, setQuery] = useState("");
  const [submittedQuery, setSubmittedQuery] = useState("");
  const { context, search } = useProductFinder(store, aisle, submittedQuery);
  const place = context.data;
  const isArabic = i18n.language === "ar";
  const missingStore = context.error instanceof ApiError && context.error.status === 404;

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const nextQuery = query.trim();
    if (!nextQuery || !place) return;
    if (nextQuery === submittedQuery) {
      void search.refetch();
    } else {
      setSubmittedQuery(nextQuery);
    }
  }

  return (
    <>
      {context.isPending && <p role="status">{t("loadingLocation")}</p>}
      {context.isError && (
        <div className="feedback">
          <p role="alert">{t(missingStore ? "storeNotFound" : "locationUnavailable")}</p>
          {!missingStore && (
            <button type="button" onClick={() => void context.refetch()}>{t("retry")}</button>
          )}
        </div>
      )}
      {place && (
        <div className="location">
          <p dir="auto">{isArabic ? place.store.name_ar : place.store.name_en}</p>
          {place.aisle ? (
            <p>
              {t("currentAisle")} <strong><bdi>{place.aisle.code}</bdi></strong>
            </p>
          ) : aisle && <p>{t("unknownAisle")}</p>}
        </div>
      )}

      <form className="search-form" role="search" onSubmit={handleSubmit}>
        <label htmlFor="product-query">{t("searchLabel")}</label>
        <div className="search-controls">
          <input
            id="product-query"
            type="search"
            dir="auto"
            autoComplete="off"
            maxLength={80}
            placeholder={t("searchPlaceholder")}
            value={query}
            onChange={(event) => {
              const nextQuery = event.target.value;
              setQuery(nextQuery);
              if (!nextQuery.trim()) setSubmittedQuery("");
            }}
            required
            disabled={!place}
          />
          <button type="submit" disabled={!place || !query.trim()}>{t("search")}</button>
        </div>
      </form>

      <div>
        <div aria-live="polite" aria-atomic="true">
          {search.isFetching && <p>{t("searching")}</p>}
          {search.isError && <p>{t("searchUnavailable")}</p>}
          {search.isSuccess && !search.isFetching && !search.data.length && <p>{t("empty")}</p>}
          {search.isSuccess && !search.isFetching && !!search.data.length && (
            <p className="visually-hidden">{t("resultsAvailable")}</p>
          )}
        </div>
        {search.isSuccess && !!search.data.length && <ProductResults products={search.data} />}
      </div>
    </>
  );
}
