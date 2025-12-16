import os

basedir = os.path.abspath(os.path.dirname(__file__))


# 建议从环境变量设置配置，并在环境未定义该变量时提供一个回退值
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    # Flask-SQLAlchemy 配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
                              'sqlite:///' + os.path.join(basedir, 'app.db')
