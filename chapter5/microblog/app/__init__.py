from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from config import Config

# 初始化
app = Flask(__name__)
app.config.from_object(Config)  # 读取配置文件
db = SQLAlchemy(app)
migrate = Migrate(app, db)
login = LoginManager(app)
login.login_view = 'login'  # 在用户查看应用的某些页面之前强制其登录

from app import routes, models
