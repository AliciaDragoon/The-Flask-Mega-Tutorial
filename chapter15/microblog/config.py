import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))

# 导入包含环境变量的 .env 文件。
# Flask 期望其自身的配置变量放在.flaskenv 中，而应用程序的配置变量（包括一些可能涉及敏感信息的变量）则放在.env 中。注意不要将 .env 文件添加到源代码管理中。你不希望包含密码和其他敏感信息的文件被纳入你的代码仓库。
load_dotenv(os.path.join(basedir, ".env"))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "you-will-never-guess"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL"
    ) or "sqlite:///" + os.path.join(basedir, "app.db")
    MAIL_SERVER = os.environ.get("MAIL_SERVER")
    MAIL_PORT = int(os.environ.get("MAIL_PORT") or 25)
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS") is not None
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    ADMINS = ["your-email@example.com"]
    LANGUAGES = ["en", "es"]
    MS_TRANSLATOR_KEY = os.environ.get("MS_TRANSLATOR_KEY")
    POSTS_PER_PAGE = 25
