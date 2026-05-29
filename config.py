import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL  = os.getenv("DATABASE_URL", "sqlite:///inventario.db")
SECRET_KEY    = os.getenv("SECRET_KEY", "dev-secret-inventario")
DEBUG         = os.getenv("DEBUG", "True") == "True"
ENV           = os.getenv("ENV", "development")
STOCK_ALERT_EMAIL = os.getenv("STOCK_ALERT_EMAIL", "admin@inventario.gt")
