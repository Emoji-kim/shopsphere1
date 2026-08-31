from datetime import datetime, timezone
from xml.sax.saxutils import escape

from flask import current_app

from app.repositories.product_repository import ProductRepository
from app.repositories.category_repository import CategoryRepository
from app.models.product import ProductStatus


class SeoService:
    """
    Sitemap/robots.txt are the one place in this API that deliberately does
    NOT use the {success, message, data, errors} envelope — they have to
    conform to the sitemap protocol / robots.txt spec for search engine
    crawlers, not our own API contract. Product/category SEO metadata
    (seo_title, seo_description, meta_keywords) is already returned by the
    normal product/category detail endpoints for the frontend to render as
    <meta> tags — this module only covers the two crawler-facing artifacts.
    """

    @staticmethod
    def generate_sitemap_xml() -> str:
        base_url = current_app.config["FRONTEND_BASE_URL"].rstrip("/")
        now = datetime.now(timezone.utc).date().isoformat()

        urls = [(base_url + "/", now)]

        for category in CategoryRepository.list_all():
            urls.append((f"{base_url}/categories/{escape(category.slug)}", now))

        products = ProductRepository.list_all_admin(status=ProductStatus.PUBLISHED, page=1, per_page=10000)
        for product in products.items:
            urls.append((f"{base_url}/products/{escape(product.slug)}", product.updated_at.date().isoformat()))

        entries = "\n".join(
            f"  <url>\n    <loc>{escape(loc)}</loc>\n    <lastmod>{lastmod}</lastmod>\n  </url>"
            for loc, lastmod in urls
        )
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{entries}\n"
            "</urlset>"
        )

    @staticmethod
    def generate_robots_txt() -> str:
        base_url = current_app.config["FRONTEND_BASE_URL"].rstrip("/")
        return "User-agent: *\nAllow: /\nSitemap: {}/sitemap.xml\n".format(base_url)
