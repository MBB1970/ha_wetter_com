"""Konstanten für wetter.com Sonnenstunden."""

DOMAIN = "wettercom_sonne"

API_URL = "https://forecast.meteonomiqs.com/v4_0/forecast2/{lat}/{lon}"

CONF_MONTHLY_LIMIT = "monthly_limit"
CONF_FETCH_TIME = "fetch_time"
CONF_INCLUDE_TODAY = "include_today"

DEFAULT_MONTHLY_LIMIT = 100
DEFAULT_FETCH_TIME = "23:50:00"
DEFAULT_INCLUDE_TODAY = False

MAX_DAYS = 14
