# 如果在构建容器镜像时发现问题，可以尝试使用较旧的 Python 版本，这可以通过在标签中添加所需版本作为前缀来实现。例如， 3.11-slim 标签会安装 Python 3.11。
FROM python:slim

# COPY 命令将文件从您的机器传输到容器的文件系统。该命令接受两个或更多参数，即源文件和目标文件或目录。源文件必须相对于 Dockerfile 所在的目录。目标可以是绝对路径，也可以是相对于当前目录的路径，默认情况下是容器文件系统的根目录。
COPY requirements.txt requirements.txt
# 安装所有依赖项
RUN pip install -r requirements.txt
# 显式安装
RUN pip install gunicorn pymysql cryptography

# 复制应用包、包含数据库迁移的 `migrations` 目录，以及顶级目录下的 `microblog.py` 和 `config.py` 脚本，将应用程序安装到容器中
COPY app app
COPY migrations migrations
COPY microblog.py config.py boot.sh ./

# 显式赋予 boot.sh 可执行权限，以兼容Windows系统
RUN chmod a+x boot.sh

# 在容器内部设置一个环境变量
ENV FLASK_APP microblog.py

# 编译翻译文件。必须先在环境中设置 `FLASK_APP` 变量，否则该命令将无法找到应用程序实例以及自定义的子命令
RUN flask translate compile

# 配置该容器将用于其服务器的端口
EXPOSE 5000

# 使用此镜像启动容器时应执行的默认命令，启动应用程序网络服务器
ENTRYPOINT ["./boot.sh"]
