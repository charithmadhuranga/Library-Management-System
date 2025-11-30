from datetime import timedelta

SECRET_KEY = "change_this_secret_key_to_a_long_random_value"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24
REFRESH_TOKEN_EXPIRE_DAYS = 7
DATABASE_URL = "sqlite:///library.db"
