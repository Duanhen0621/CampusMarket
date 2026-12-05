# 校园闲置物二手置换平台

课程设计项目：前后端分离的校园二手交易平台。
设计文档见 [软件设计说明书.md](软件设计说明书.md)，协作规范见 [Git 协作规范.md](Git%20协作规范.md)。

## 功能

- **用户与认证**：注册（支持昵称）、登录、JWT 鉴权、封禁拦截、昵称/手机号/密码修改
- **商品**：图片上传压缩、发布、搜索分页、详情、编辑重审、下架、管理员审核（支持预览完整详情）
- **互动**：商品留言、收藏/取消收藏、我的收藏
- **订单**：发起订单、卖家确认、完成/取消、我的订单
- **管理**：商品审核、举报处理、用户封禁/解封、管理员申请审批、撤销管理员
- **角色**：学生（0）、管理员（1）、超级管理员（2）
- **UI**：Vue 3 + Element Plus，"清新校园"主题

## 技术栈

Vue 3 · Vite · Element Plus · Pinia · Vue Router · Axios  
FastAPI · SQLAlchemy · Pydantic · Uvicorn · Alembic · JWT  
MySQL 8.0

## 目录结构

```
backend/
  app/            routers / services / models / schemas / core / db
  alembic/        数据库迁移
  tests/          pytest 接口测试
  static/uploads/ 上传图片
frontend/         Vue 3 前端（views / components / router / stores / api）
scripts/          start_demo.sh、install_cloudflared.sh
resource/         E-R 图、UML 类图、流转图
tools/            图表生成、演示数据脚本
```

## 快速启动

数据库为 `CampusMarket`，连接信息在 `backend/.env`。

```bash
# 后端
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # 按本机 MySQL 账号密码修改
.venv/bin/python -m uvicorn app.main:app --reload --port 8000
```

```bash
# 前端
cd frontend
npm install
npm run dev
```

- 前端：<http://127.0.0.1:5173>
- 接口文档：<http://127.0.0.1:8000/docs>
- 健康检查：<http://127.0.0.1:8000/api/v1/health>

## 演示与公网访问

一条命令启动后端、前端生产预览和 Cloudflare Quick Tunnel：

```bash
./scripts/start_demo.sh            # 输出 https://xxxx.trycloudflare.com
./scripts/start_demo.sh --no-tunnel # 只本地，访问 http://127.0.0.1:8080
```

<details>
<summary>手动启动（三个终端）</summary>

```bash
# 终端 1：后端
cd backend && .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 终端 2：前端生产预览
cd frontend && npm run build && npm run preview -- --host 127.0.0.1 --port 8080

# 终端 3：公网隧道
~/.local/bin/cloudflared tunnel --url http://127.0.0.1:8080 --no-autoupdate --protocol http2
```

</details>

Quick Tunnel 地址每次启动都会变化，且链接有效期内任何拿到地址的人都能访问；演示结束请关闭隧道。脚本会使用 HTTP/2，并对临时 DNS 故障自动重试。

## 演示账号

密码均与学号相同：

- **超级管理员**：`20260000`（平台管理员）
- **管理员**：`20260001`（阿杰）
- **学生**：`20260002` 小满、`20260003`（无昵称）、`20260004` 小雨、`20260005` 阿哲、`20260006` 栗子、`20260007` 木木

演示库当前包含 8 个用户、24 件商品、21 条留言、11 条收藏、11 个订单、7 条举报、5 条管理员申请。

## 测试

```bash
cd backend
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest -q
```

测试使用独立数据库 `CampusMarketTest`，不会影响演示数据。用例明细见 [测试记录.md](测试记录.md)。

## 文档

- [软件设计说明书.md](软件设计说明书.md)
- [测试记录.md](测试记录.md)
- [Git 协作规范.md](Git%20协作规范.md)
