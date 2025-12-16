from flask import Flask
from config import Config

app = Flask(__name__)
app.config.from_object(Config)  # 读取配置文件

from app import routes
