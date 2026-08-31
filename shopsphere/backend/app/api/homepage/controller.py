from app.extensions import cache
from app.utils.response import success_response
from app.utils.cache_keys import HOMEPAGE_CACHE_KEY
from app.api.homepage.service import HomepageService


@cache.cached(timeout=60, key_prefix=HOMEPAGE_CACHE_KEY)
def get_homepage():
    return success_response(HomepageService.get_layout())
