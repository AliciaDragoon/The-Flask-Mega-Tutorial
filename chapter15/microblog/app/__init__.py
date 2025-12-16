import logging
from logging.handlers import SMTPHandler, RotatingFileHandler
import os
from flask import Flask, request, current_app
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_mail import Mail
from flask_moment import Moment
from flask_babel import Babel, lazy_gettext as _l
from config import Config


def get_locale():
    return request.accept_languages.best_match(current_app.config["LANGUAGES"])


db = SQLAlchemy()
migrate = Migrate()
login = LoginManager()
login.login_view = "auth.login"
login.login_message = _l("Please log in to access this page.")
mail = Mail()
moment = Moment()
babel = Babel()


def create_app(config_class=Config):
    # 应用程序工厂函数
    app = Flask(__name__)
    app.config.from_object(config_class)

    # 在工厂函数中创建应用程序实例时，必须在扩展实例上调用` init_app() `方法，以将其绑定到当前已知的应用程序。
    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)
    mail.init_app(app)
    moment.init_app(app)
    babel.init_app(app, locale_selector=get_locale)

    # 将错误蓝图注册到应用程序中。
    from app.errors import bp as errors_bp

    app.register_blueprint(errors_bp)

    # 将认证蓝图注册到应用程序中。
    from app.auth import bp as auth_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    # register_blueprint() 调用有一个额外的可选参数 url_prefix。
    # Flask 允许将蓝图附加到 URL 前缀下，因此蓝图中定义的任何路由在其 URL 中都会带有此前缀。在许多情况下，这作为一种“命名空间”非常有用，可以将蓝图中的所有路由与应用程序或其他蓝图中的其他路由分开。
    # 对于认证，让所有路由都以 /auth 开头会很好。因此，现在登录 URL 将是 http://localhost:5000/auth/login。由于使用 url_for() 来生成 URL，所以所有 URL 都会自动包含此前缀。

    from app.main import bp as main_bp

    app.register_blueprint(main_bp)

    # 将自定义应用程序命令的蓝图注册到应用程序中。
    from app.cli import bp as cli_bp

    app.register_blueprint(cli_bp)

    # 在单元测试期间跳过电子邮件和文件日志记录。
    if not app.debug and not app.testing:
        if app.config["MAIL_SERVER"]:
            auth = None
            if app.config["MAIL_USERNAME"] or app.config["MAIL_PASSWORD"]:
                auth = (app.config["MAIL_USERNAME"], app.config["MAIL_PASSWORD"])
            secure = None
            if app.config["MAIL_USE_TLS"]:
                secure = ()
            mail_handler = SMTPHandler(
                mailhost=(app.config["MAIL_SERVER"], app.config["MAIL_PORT"]),
                fromaddr="no-reply@" + app.config["MAIL_SERVER"],
                toaddrs=app.config["ADMINS"],
                subject="Microblog Failure",
                credentials=auth,
                secure=secure,
            )
            mail_handler.setLevel(logging.ERROR)
            app.logger.addHandler(mail_handler)

        if not os.path.exists("logs"):
            os.mkdir("logs")
        file_handler = RotatingFileHandler(
            "logs/microblog.log", maxBytes=10240, backupCount=10
        )
        file_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]"
            )
        )
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info("Microblog startup")

    return app


from app import models
