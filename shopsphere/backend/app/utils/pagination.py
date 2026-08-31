from flask import current_app, request


def get_pagination_params():
    default_size = current_app.config.get("DEFAULT_PAGE_SIZE", 20)
    max_size = current_app.config.get("MAX_PAGE_SIZE", 100)

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", default_size, type=int)

    page = max(page, 1)
    per_page = min(max(per_page, 1), max_size)
    return page, per_page


def serialize_pagination(pagination, serialize_fn):
    return {
        "items": [serialize_fn(item) for item in pagination.items],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total_items": pagination.total,
            "total_pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
        },
    }
