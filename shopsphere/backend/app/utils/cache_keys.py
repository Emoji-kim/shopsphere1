CATEGORY_TREE_CACHE_KEY = "categories_tree"
HOMEPAGE_CACHE_KEY = "homepage_layout"
PUBLIC_SETTINGS_CACHE_KEY = "settings_public"


def invalidate_storefront_cache():
    """
    Call after any write that could change what the cached storefront
    reads return: categories, products, banners, or settings. Homepage
    aggregates all of them, so it's invalidated alongside whichever more
    specific key changed rather than trying to track exactly which write
    affects which cache — writes here are rare (admin actions) compared to
    the reads being cached (every storefront visitor), so a little extra
    invalidation is a good trade for not having to reason about it per call site.
    """
    from app.extensions import cache

    cache.delete(CATEGORY_TREE_CACHE_KEY)
    cache.delete(HOMEPAGE_CACHE_KEY)
    cache.delete(PUBLIC_SETTINGS_CACHE_KEY)
