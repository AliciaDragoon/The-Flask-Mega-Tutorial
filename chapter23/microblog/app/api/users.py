# API 的核心功能
import sqlalchemy as sa
from flask import request, url_for, abort
from app import db
from app.models import User
from app.api import bp
from app.api.auth import token_auth
from app.api.errors import bad_request


@bp.route('/users/<int:id>', methods=['GET'])
# 添加@token_auth.login_required 装饰器，使用令牌认证保护用户路由
@token_auth.login_required
def get_user(id):
    # 返回一个用户
    # 当 id 不存在时，中止请求并向客户端返回 404 错误。省去了检查查询结果的步骤
    # to_dict() 方法用于生成所选用户的资源表示字典，Flask 在将其返回给客户端时会自动将其转换为 JSON
    return db.get_or_404(User, id).to_dict()


@bp.route('/users', methods=['GET'])
@token_auth.login_required
def get_users():
    # 返回所有用户的集合
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    return User.to_collection_dict(sa.select(User), page, per_page,
                                   'api.get_users')


@bp.route('/users/<int:id>/followers', methods=['GET'])
@token_auth.login_required
def get_followers(id):
    # 返回关注者
    user = db.get_or_404(User, id)
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    return User.to_collection_dict(user.followers.select(), page, per_page,
                                   'api.get_followers', id=id)


@bp.route('/users/<int:id>/following', methods=['GET'])
@token_auth.login_required
def get_following(id):
    # 返回被关注用户
    user = db.get_or_404(User, id)
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    return User.to_collection_dict(user.following.select(), page, per_page,
                                   'api.get_following', id=id)


@bp.route('/users', methods=['POST'])
def create_user():
    # 注册新用户
    # Flask 提供了get_json()方法来从请求中提取 JSON 主体，并将其作为 Python 结构返回
    # 如果客户端发送的内容不是 JSON 格式，此方法可能导致请求失败并返回 415 状态码（不支持的媒体类型）；如果 JSON 内容格式错误，则可能返回 400 状态码（错误的请求），这两种情况都将由 app/api/errors.py 中的`bad_request()`处理程序处理。
    data = request.get_json()
    # 如果缺少以下其中任何一个,使用 app/api/errors.py 模块中的 bad_request() 辅助函数向客户端返回错误
    # 另外确保 username 和 email 字段未被其他用户使用，根据提供的用户名和电子邮件从数据库中加载用户，如果其中任何一项返回有效用户，也会向客户端返回错误。
    if 'username' not in data or 'email' not in data or 'password' not in data:
        return bad_request('must include username, email and password fields')
    if db.session.scalar(sa.select(User).where(
            User.username == data['username'])):
        return bad_request('please use a different username')
    if db.session.scalar(sa.select(User).where(
            User.email == data['email'])):
        return bad_request('please use a different email address')
    user = User()
    #  new_user 参数被设置为 True ，以便它也接受通常不属于用户表示形式的 password 字段。
    user.from_dict(data, new_user=True)
    db.session.add(user)
    db.session.commit()
    # 返回的响应将是新用户的表示，使用to_dict() 生成了该负载
    # 创建新实体时使用POST 请求，状态码为201
    # HTTP 协议要求 201 响应包含一个 Location 头部，该头部设置为新资源的 URL，使用 url_for() 来生成它。
    return user.to_dict(), 201, {'Location': url_for('api.get_user',
                                                     id=user.id)}


@bp.route('/users/<int:id>', methods=['PUT'])
@token_auth.login_required
def update_user(id):
    # 修改用户
    # 安全认证。防止用户尝试修改其他用户的账户
    if token_auth.current_user().id != id:
        # 如果发现请求的用户 ID 与认证用户的 ID 不匹配，那么返回一个 403 错误响应，这表明客户端没有执行所请求操作的权限。
        abort(403)
    # 若未找到用户则返回 404 错误
    user = db.get_or_404(User, id)
    data = request.get_json()
    # 验证username 和 email 字段是否与其他用户冲突，如果任何一项验证失败，向客户端返回 400 错误。
    if 'username' in data and data['username'] != user.username and \
        db.session.scalar(sa.select(User).where(
            User.username == data['username'])):
        return bad_request('please use a different username')
    if 'email' in data and data['email'] != user.email and \
        db.session.scalar(sa.select(User).where(
            User.email == data['email'])):
        return bad_request('please use a different email address')
    # 数据验证通过后，导入客户端提供的所有数据，然后将更改提交到数据库。该请求的响应会向用户返回更新后的用户表示，并附带默认的 200 状态码。
    user.from_dict(data, new_user=False)
    db.session.commit()
    return user.to_dict()
