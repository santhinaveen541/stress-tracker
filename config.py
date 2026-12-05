import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")

    DB_HOST = os.getenv("MYSQLHOST", "localhost")
    DB_USER = os.getenv("MYSQLUSER", "root")
    DB_PASSWORD = os.getenv("MYSQLPASSWORD", "")
    DB_NAME = os.getenv("MYSQLDATABASE", "stresstrack")
    DB_PORT = int(os.getenv("MYSQLPORT", 3306))