from urllib.parse import urlsplit
from flask import render_template, flash, redirect, url_for, request
from flask_login import login_user, logout_user, current_user, login_required
import sqlalchemy as sa
from app import app, db
from app.forms import LoginForm, RegistrationForm
from app.models import User


@app.route('/')
@app.route('/index')
@login_required  # 当未登录用户访问使用 @login_required 装饰器保护的视图函数时，装饰器会将用户重定向到登录页面，但会在此次重定向中包含一些额外信息，以便应用程序在登录后能返回原始页面。
def index():
    posts = [
        {
            'author': {'username': 'John'},
            'body': 'Beautiful day in Portland!'
        },
        {
            'author': {'username': 'Susan'},
            'body': 'The Avengers movie was so cool!'
        }
    ]
    return render_template('index.html', title='Home', posts=posts)


# 用户登录
@app.route('/login', methods=['GET', 'POST'])
def login():
    # 如果已经登录，则重定向到首页
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    # 查询用户名
    if form.validate_on_submit():
        user = db.session.scalar(
            sa.select(User).where(User.username == form.username.data))  # 查找用户名与表单中提交的用户名相匹配的用户记录
        if user is None or not user.check_password(form.password.data):  # 如果用户不存在或密码不匹配
            flash('Invalid username or password')
            return redirect(url_for('login'))
        login_user(user, remember=form.remember_me.data)  # 如果用户名和密码都正确，将用户标记为已登录
        # return redirect(url_for('index'))
        # return render_template('login.html', title='Sign In', form=form)
        # 登录后重定向到之前的页面
        next_page = request.args.get('next')
        if not next_page or urlsplit(next_page).netloc != '':  # 如果登录 URL 中没有 next 参数，则用户将被重定向到首页
            next_page = url_for('index')
        return redirect(next_page)
    return render_template('login.html', title='Sign In', form=form)


# 用户登出
@app.route('/logout')
def logout():
    logout_user()  # 将用户标记为未登录
    return redirect(url_for('index'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)
