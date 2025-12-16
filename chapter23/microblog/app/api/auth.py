# 基础认证支持
import sqlalchemy as sa
from flask_httpauth import HTTPBasicAuth, HTTPTokenAuth
from app import db
from app.models import User
from app.api.errors import error_response

basic_auth = HTTPBasicAuth()
token_auth = HTTPTokenAuth()


@basic_auth.verify_password
def verify_password(username, password):
    # 验证函数接收客户端提供的用户名和密码，若凭证有效则返回认证用户，否则返回 None 
    user = db.session.scalar(sa.select(User).where(User.username == username))
    if user and user.check_password(password):
        return user
    # 认证后的用户将作为 basic_auth.current_user() 可用，以便在 API 视图函数中使用。


@basic_auth.error_handler
def basic_auth_error(status):
    # 在认证无效的情况下返回 401。HTTP 标准将 401 错误定义为“未授权”错误。HTTP 客户端知道，当它们收到此错误时，需要重新发送带有有效凭据的请求。
    return error_response(status)


@token_auth.verify_token
def verify_token(token):
    # 使用 User.check_token() 来定位拥有所提供令牌的用户并返回该用户。 None 返回会导致客户端因认证错误而被拒绝。
    return User.check_token(token) if token else None


@token_auth.error_handler
def token_auth_error(status):
    # token验证失败
    return error_response(status)
