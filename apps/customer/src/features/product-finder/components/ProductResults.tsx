import { useTranslation } from "react-i18next";

import type { ProductMatch } from "../api/product-finder";

interface ProductResultsProps {
  products: ProductMatch[];
}

export function ProductResults({ products }: ProductResultsProps) {
  const { t, i18n } = useTranslation();
  const isArabic = i18n.language === "ar";

  return (
    <section aria-labelledby="results-title">
      <h2 id="results-title">{t("results")}</h2>
      <ul className="product-list">
        {products.map((product) => (
          <li key={product.id} className="product-card">
            <h3 lang={isArabic ? "ar" : "en"} dir="auto">
              {isArabic ? product.name_ar : product.name_en}
            </h3>
            <p className="secondary-name" lang={isArabic ? "en" : "ar"} dir="auto">
              {isArabic ? product.name_en : product.name_ar}
            </p>
            <ul className="shelf-list">
              {product.locations.map((location) => (
                <li key={JSON.stringify([location.aisle_code, location.shelf_code])}>
                  <div className="shelf-codes">
                    <span>{t("aisle")} <strong><bdi>{location.aisle_code}</bdi></strong></span>
                    <span>{t("shelf")} <strong><bdi>{location.shelf_code}</bdi></strong></span>
                  </div>
                  <span className="aisle-name" dir="auto">
                    {isArabic ? location.aisle_name_ar : location.aisle_name_en}
                  </span>
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ul>
    </section>
  );
}
