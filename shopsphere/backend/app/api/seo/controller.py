from flask import Response

from app.api.seo.service import SeoService


def sitemap():
    xml = SeoService.generate_sitemap_xml()
    return Response(xml, mimetype="application/xml")


def robots_txt():
    text = SeoService.generate_robots_txt()
    return Response(text, mimetype="text/plain")
