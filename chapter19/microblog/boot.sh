#!/bin/bash
# Docker 容器启动脚本
# 如果你启动 MySQL 容器后立即启动应用容器，当 boot.sh 脚本尝试运行 flask db upgrade 时，可能会因为数据库尚未准备好接受连接而失败。
while true; do
# 添加一个重试循环，检查 flask db upgrade 命令的退出码，若非零则判定为出现异常，于是等待五秒后重新尝试执行。
    flask db upgrade
    if [[ "$?" == "0" ]]; then
        break
    fi
    echo Deploy command failed, retrying in 5 secs...
    sleep 5
done
exec gunicorn -b :5000 --access-logfile - --error-logfile - microblog:app
