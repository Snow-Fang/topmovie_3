# TopMovie 3 MySQL 学习指南

## 为什么用 MySQL

MySQL 是国内企业最常用的关系型数据库。这个项目使用 SQLAlchemy，所以只需要修改 `DATABASE_URL`，就可以在 SQLite、MySQL、PostgreSQL 之间切换。

## 本地 MySQL 配置

本机默认连接：

```text
主机：127.0.0.1
端口：3306
用户：root
密码：123456
数据库：movie_db
```

启动后端前确认数据库已创建：

```sql
CREATE DATABASE IF NOT EXISTS movie_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

## 启动命令

```powershell
cd backend
.\.venv\Scripts\python -m uvicorn topmovie.main:app --host 127.0.0.1 --port 8000
```

后端启动时会自动建表、导入 Top30 电影、初始化角色权限和管理员。

前端：

```powershell
cd frontend
npm run dev
```

访问 `http://127.0.0.1:5176`，默认管理员 `admin / admin123`。

## 可以在 DBeaver 中查看的表

```text
actors          演员
directors       导演
studios         出品公司
movies          电影
movie_actors    电影-演员关系

users           用户
roles           角色
rights          权限
user_roles      用户-角色关系
role_rights     角色-权限关系
audit_logs      审计日志
```

## 上线时改用 MySQL

1. 在 Railway 添加 MySQL：

```bash
railway add --database mysql
```

2. 获取 MySQL 连接串
3. 设置环境变量：

```text
DATABASE_URL=mysql+pymysql://user:password@host:3306/dbname
```

4. 重新部署后端

代码无需改动，SQLAlchemy 会自动处理 MySQL 方言。
