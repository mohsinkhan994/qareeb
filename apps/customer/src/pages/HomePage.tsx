import { useTranslation } from "react-i18next";

import { ProductFinder } from "../features/product-finder/components/ProductFinder";
import { setShopperLanguage } from "../shared/i18n";

export function HomePage() {
  const { t, i18n } = useTranslation();
  const params = new URLSearchParams(window.location.search);
  const store = params.get("store")?.trim() || import.meta.env.VITE_DEFAULT_STORE || "demo";
  const aisle = params.get("aisle")?.trim() || null;

  return (
    <div className="shopper-shell">
      <header className="shopper-header">
        <p className="brand">{t("brand")}</p>
        <div className="language-toggle" role="group" aria-label={t("language")}>
          <button
            type="button"
            lang="en"
            aria-pressed={i18n.language === "en"}
            onClick={() => setShopperLanguage("en")}
          >
            English
          </button>
          <button
            type="button"
            lang="ar"
            aria-pressed={i18n.language === "ar"}
            onClick={() => setShopperLanguage("ar")}
          >
            العربية
          </button>
        </div>
      </header>
      <main>
        <h1>{t("title")}</h1>
        <ProductFinder store={store} aisle={aisle} />
      </main>
    </div>
  );
}
