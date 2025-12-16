# 自定义错误处理器
from flask import render_template
from app import app, db


@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()  # 为确保任何失败的数据库会话不会干扰模板触发的数据库访问，我执行了会话回滚操作。这将使会话重置为干净状态。
    return render_template('500.html'), 500
