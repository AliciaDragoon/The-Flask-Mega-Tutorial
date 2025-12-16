from threading import Thread
from flask import current_app
from flask_mail import Message
from app import mail


def send_async_email(app, msg):
    with app.app_context():
        mail.send(msg)


# 发送带附件的电子邮件
def send_email(
    subject, sender, recipients, text_body, html_body, attachments=None, sync=False
):
    msg = Message(subject, sender=sender, recipients=recipients)
    msg.body = text_body
    msg.html = html_body
    # attachments 参数将是一个元组列表，每个元组包含三个元素：文件名、媒体类型和实际文件数据。
    if attachments:
        for attachment in attachments:
            msg.attach(*attachment)
    # 同步发送
    if sync:
        mail.send(msg)
    else:
        Thread(
            target=send_async_email, args=(current_app._get_current_object(), msg)
        ).start()
