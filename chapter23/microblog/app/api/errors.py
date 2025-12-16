from werkzeug.http import HTTP_STATUS_CODES
from werkzeug.exceptions import HTTPException
from app.api import bp


# 错误响应
def error_response(status_code, message=None):
    # HTTP_STATUS_CODES 字典为每个 HTTP 状态码提供了简短的描述性名称。在错误表示中使用这些名称作为 error 字段
    payload = {"error": HTTP_STATUS_CODES.get(status_code, "Unknown error")}
    if message:
        payload["message"] = message
    return payload, status_code


# 错误请求响应。用于当客户端发送的请求中包含无效数据时
def bad_request(message):
    return error_response(400, message)


# 全局错误处理器。处理所有基于 HTTPException 类的错误
@bp.errorhandler(HTTPException)
def handle_exception(e):
    return error_response(e.code)
