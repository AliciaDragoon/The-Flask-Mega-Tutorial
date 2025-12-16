import json
import sys
import time
import sqlalchemy as sa
from flask import render_template
from rq import get_current_job
from app import create_app, db
from app.models import User, Post, Task
from app.email import send_email

# 创建应用程序和上下文
app = create_app()
app.app_context().push()


# 设置任务进度
def _set_task_progress(progress):
    job = get_current_job()
    if job:
        # 首先将百分比写入 job.meta 字典并保存到 Redis
        job.meta["progress"] = progress
        job.save_meta()
        # 然后从数据库中加载对应的任务对象
        task = db.session.get(Task, job.get_id())
        # 使用 task.user 通过现有的 add_notification() 方法向请求任务的用户推送通知
        task.user.add_notification(
            # 该通知将被命名为 task_progress，包括任务标识符和进度数值
            "task_progress",
            {"task_id": job.get_id(), "progress": progress},
        )
        # 检查进度是否已完成，完成的话同时更新数据库中任务对象的 complete 属性。
        if progress >= 100:
            task.complete = True
        db.session.commit()


# 导出文章
def export_posts(user_id):
    # 这个函数将在由 RQ（而非 Flask）控制的独立进程中运行，如果发生任何意外错误，任务将中止，RQ 会在控制台显示错误，然后返回等待新作业的状态。
    try:
        user = db.session.get(User, user_id)
        _set_task_progress(0)
        data = []
        # 通过使用 i 和 total_posts ，每次循环迭代都可以用 0 到 100 之间的数字来更新任务进度。
        i = 0
        # 在进入循环之前额外执行一次数据库查询，以便获取 total_posts 的帖子数量
        total_posts = db.session.scalar(
            sa.select(sa.func.count()).select_from(user.posts.select().subquery())
        )
        for post in db.session.scalars(
            user.posts.select().order_by(Post.timestamp.asc())
        ):
            data.append(
                {"body": post.body, "timestamp": post.timestamp.isoformat() + "Z"}
            )
            # 添加休眠的主要原因是为了让导出任务持续更长时间，即使导出的博客文章数量很少，也能看到进度条上升。
            time.sleep(5)
            i += 1
            _set_task_progress(100 * i // total_posts)

        # 向用户发送文章电子邮件
        send_email(
            "[Microblog] Your blog posts",
            sender=app.config["ADMINS"][0],
            recipients=[user.email],
            text_body=render_template("email/export_posts.txt", user=user),
            html_body=render_template("email/export_posts.html", user=user),
            attachments=[
                (
                    "posts.json",
                    "application/json",
                    json.dumps({"posts": data}, indent=4),  # 附件内容
                )
            ],
            sync=True,
        )
    except Exception:
        _set_task_progress(100)
        # 每当发生意外错误时，使用 Flask 应用程序的日志记录器对象来记录错误及其堆栈跟踪信息
        app.logger.error("Unhandled exception", exc_info=sys.exc_info())
    finally:
        # 通过将进度设置为 100%来标记任务已完成
        _set_task_progress(100)
