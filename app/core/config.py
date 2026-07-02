import os


SECRET = os.getenv("SECRET", "cambiar-en-produccion")
ALGORITHM = "HS256"
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///banco_andino.db")
ACCESS_TOKEN_EXPIRE_HOURS = 8
MAX_LOGIN_ATTEMPTS = 5
BLOCK_DURATION_MINUTES = 15
