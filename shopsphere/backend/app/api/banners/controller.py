from flask import request

from app.utils.response import success_response
from app.api.banners.schema import BannerWriteSchema, ReorderBannersSchema
from app.api.banners.service import BannerService

banner_write_schema = BannerWriteSchema()
reorder_schema = ReorderBannersSchema()


def list_banners():
    banners = BannerService.list_active()
    return success_response([b.to_dict() for b in banners])


def admin_list_banners():
    banners = BannerService.list_all_admin()
    return success_response([b.to_dict() for b in banners])


def create_banner():
    data = banner_write_schema.load(request.get_json(silent=True) or {})
    banner = BannerService.create(data)
    return success_response(banner.to_dict(), message="Banner created.", status_code=201)


def update_banner(banner_id):
    data = banner_write_schema.load(request.get_json(silent=True) or {}, partial=True)
    banner = BannerService.update(banner_id, data)
    return success_response(banner.to_dict(), message="Banner updated.")


def delete_banner(banner_id):
    BannerService.delete(banner_id)
    return success_response(message="Banner deleted.")


def reorder_banners():
    data = reorder_schema.load(request.get_json(silent=True) or {})
    BannerService.reorder(data["items"])
    return success_response(message="Banners reordered.")
