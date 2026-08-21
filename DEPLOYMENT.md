# TopMovie 部署指南（Railway + Neon）

## 1. Neon 数据库

1. 打开 Neon Console：https://console.neon.tech
2. 创建项目，复制 PostgreSQL 连接串。
3. 连接串示例（不要提交到 GitHub）：

```text
DATABASE_URL=postgresql+psycopg2://neondb_owner:密码@ep-xxx-pooler.c-xxx.aws.neon.tech/neondb?sslmode=require
```

后端首次启动会自动建表，并在空库时自动导入豆瓣 Top30 数据，不需要手动执行 seed。

## 2. Railway 后端部署

1. 打开 Railway：https://railway.com 并登录（可以用 GitHub 登录）
2. 免费试用不需要信用卡，注册后点击 `New Project`
3. 部署方式二选一：

```text
方式 A：选择 Deploy from Dockerfile，把 backend 目录作为服务根目录
方式 B：使用 Railway CLI 在 backend 目录执行 railway up
```

Railway 会识别已有的 `backend/Dockerfile` 并自动构建 FastAPI 服务。

4. 在服务的 `Variables` 中添加：

```text
DATABASE_URL=postgresql+psycopg2://你的Neon连接串
```

5. 构建完成后点击 `Settings` -> `Networking` -> `Generate Domain`，得到类似：

```text
https://topmovie-backend-production.up.railway.app
```

6. 访问 `https://你的域名/docs`，确认接口文档能打开。

## 3. Cloudflare Pages 前端部署

推荐用 Wrangler 直接部署，不需要手动设置环境变量：

```powershell
cd frontend
npm install
npm run build
npx wrangler pages deploy dist --project-name=topmovie
```

生产构建会自动把 API 地址指向 Railway；本地开发仍然使用 `127.0.0.1:8000`。

如果使用 Cloudflare 网页配置，项目参数如下：

```text
Framework preset: Vite
Root directory: frontend
Build command: npm install && npm run build
Build output directory: dist
```

可选：在 `Environment Variables` 中添加：

```text
VITE_API_BASE_URL=https://你的Railway域名
```

点击 `Save and Deploy`，等待重新部署完成，然后访问 `https://你的项目名.pages.dev`。

## 4. 验证

- 后端 `/docs` 可以打开
- 前端电影列表显示 30 部电影
- 分析页的票房、评分、年份排名可以正常加载
- 手机通过链接可以直接访问

## 5. 中国大陆访问说明

Railway 的 `*.up.railway.app` 和 Cloudflare 的 `*.pages.dev` 在大陆访问可能不稳定。要稳定给大陆朋友使用，后续需要自定义域名或国内部署。
