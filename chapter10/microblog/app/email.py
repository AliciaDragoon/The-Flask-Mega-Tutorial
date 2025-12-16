from threading import Thread
from flask import render_template
from flask_mail import Message
from app import app, mail


def send_async_email(app, msg):
    """
        异步发送邮件
        send_async_email 函数现在在一个后台线程中运行，由 send_email() 最后一行中的 Thread 类调用。
    """
    with app.app_context():
        mail.send(msg)


def send_email(subject, sender, recipients, text_body, html_body):
    """
        创建邮件消息对象，包含主题、发件人、收件人、文本内容和HTML内容
    """
    msg = Message(subject, sender=sender, recipients=recipients)
    msg.body = text_body
    msg.html = html_body
    Thread(target=send_async_email, args=(app, msg)).start()
    # 邮件发送在该线程中执行，处理完成后线程会自动结束并清理自身。相比启动一个新进程，启动后台线程来发送邮件消耗的资源要少得多


def send_password_reset_email(user):
    """
        发送密码重置邮件
        邮件的文本和 HTML 内容是使用 render_template() 函数从模板生成的。
        模板接收用户和令牌作为参数，从而可以生成个性化的邮件消息。
    """
    token = user.get_reset_password_token()
    send_email('[Microblog] Reset Your Password',
               sender=app.config['ADMINS'][0],
               recipients=[user.email],
               text_body=render_template('email/reset_password.txt',
                                         user=user, token=token),
               html_body=render_template('email/reset_password.html',
                                         user=user, token=token))
