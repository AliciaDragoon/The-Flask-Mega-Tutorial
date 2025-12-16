from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from config import Config

# 初始化
app = Flask(__name__)
app.config.from_object(Config)  # 读取配置文件
db = SQLAlchemy(app)
migrate = Migrate(app, db)

from app import routes, models
