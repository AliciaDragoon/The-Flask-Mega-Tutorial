# 错误响应的内容协商
from flask import render_template, request
from app import db
from app.errors import bp
from app.api.errors import error_response as api_error_response


def wants_json_response():
    # 比较客户端在其首选格式列表中选定的 JSON 或 HTML 偏好。如果 JSON 的优先级高于 HTML，那么返回一个 JSON 响应。否则，返回基于模板的原始 HTML 响应。
    return (
        request.accept_mimetypes["application/json"]
        >= request.accept_mimetypes["text/html"]
    )


@bp.app_errorhandler(404)
def not_found_error(error):
    if wants_json_response():
        return api_error_response(404)
    return render_template("errors/404.html"), 404


@bp.app_errorhandler(500)
def internal_error(error):
    db.session.rollback()
    if wants_json_response():
        return api_error_response(500)
    return render_template("errors/500.html"), 500
