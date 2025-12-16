# 生成用户令牌
from app import db
from app.api import bp
from app.api.auth import basic_auth, token_auth


@bp.route('/tokens', methods=['POST'])
# 指示 Flask-HTTPAuth 验证认证，并且只有在提供的凭据有效时才允许函数运行。
@basic_auth.login_required
def get_token():
    token = basic_auth.current_user().get_token()
    # 令牌生成后会执行一次数据库提交，以确保令牌及其过期时间被写回数据库
    db.session.commit()
    return {'token': token}


@bp.route('/tokens', methods=['DELETE'])
@token_auth.login_required
def revoke_token():
    # 撤销令牌。该方法会重置令牌的过期日期
    token_auth.current_user().revoke_token()
    db.session.commit()
    # 此请求的响应没有正文，因此返回一个空字符串。将响应的状态码设置为 204，这是用于没有响应正文的成功请求的代码。
    return '', 204
