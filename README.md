# 校园闲置物二手置换平台

课程设计项目。设计文档见 [软件设计说明书.md](软件设计说明书.md)，协作流程见 [Git 协作规范.md](Git%20协作规范.md)。

## 目录结构

```
backend/            FastAPI 后端
  app/
    routers/        路由层（Controller）
    services/       业务逻辑层
    models/         SQLAlchemy 模型（6 张表）
    schemas/        Pydantic 校验模型
    core/           配置 / JWT / 工具
    db/             数据库会话
  static/uploads/   图片上传目录（/uploads 前缀对外访问）
frontend/           Vue3 + Vite + Element Plus 前端
resource/           设计图（E-R 图、UML 类图、流转图）
tools/              图表生成脚本
```

## 当前状态

- 后端可启动，`/api/v1/health` 正常，Swagger 文档 `/docs` 可访问
- 7 张数据表已通过 Alembic 建表（`alembic upgrade head`）
- **Auth/User 模块已实现**：注册（支持昵称）、登录、JWT 鉴权、封禁拦截、昵称/手机号/密码修改
- **Item 模块已实现**：图片上传与压缩、发布、列表/搜索/分页、详情、编辑重审、下架、管理员审核
- **Interaction 模块已实现**：商品留言（发布/列表）、收藏/取消收藏、我的收藏
- **Order 模块已实现**：发起订单、我的订单、卖家确认、完成交易、取消订单
- **Admin/举报模块已实现**：提交举报（商品/用户）、我的举报、管理员查看与处理举报工单、用户管理（封禁/解封/撤销管理员）
- **管理员申请已实现**：学生提交申请、超级管理员审批；角色分为学生（0）、管理员（1）、超级管理员（2）
- 五个核心业务模块的全部接口均已实现
- 前端页面与路由：首页 / 商品详情 / 登录注册 / 发布 / 个人中心 / 管理后台
- 首页、发布、商品编辑、商品详情（留言/收藏/举报）、我的发布/收藏/订单/举报、资料与密码修改、管理员申请、管理后台审核（支持预览完整详情）/举报/用户管理均已接入真实接口；全站优先显示用户昵称，未设置时显示学号
- UI 采用“清新校园”主题（薄荷绿 + 天蓝，首页带 Hero 横幅）

## 演示数据

当前演示库（2026-11-25）包含：

| 项目 | 数量 |
|---|---|
| 用户 | 8 |
| 商品 | 24（展示中 15、待审核 2、已驳回 2、已售出/下架 5） |
| 留言 | 21 |
| 收藏 | 11 |
| 订单 | 11（待确认 3、交易中 2、已完成 4、已取消 2） |
| 举报工单 | 7（待处理 5、已处理 1、已驳回 1） |
| 管理员申请 | 5（待审批 2、已通过 2、已驳回 1） |

演示账号（密码均与学号相同）：

| 学号 | 昵称 | 角色 |
|---|---|---|
| `20260000` | 平台管理员 | 超级管理员 |
| `20260001` | 阿杰 | 管理员 |
| `20260002` | 小满 | 学生（有待审批申请） |
| `20260003` | 无（显示学号） | 学生 |
| `20260004` | 小雨 | 学生 |
| `20260005` | 阿哲 | 学生 |
| `20260006` | 栗子 | 学生（申请被驳回） |
| `20260007` | 木木 | 学生（有待审批申请） |

## 启动后端

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # 按本机 MySQL 账号密码修改 DATABASE_URL
.venv/bin/python -m uvicorn app.main:app --reload --port 8000
```

- 健康检查：<http://127.0.0.1:8000/api/v1/health>
- 接口文档：<http://127.0.0.1:8000/docs>

## 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问 <http://127.0.0.1:5173>，开发服务器已把 `/api`、`/uploads` 代理到 `127.0.0.1:8000`。

## 公网演示（本机 + Cloudflare Tunnel）

答辩时如果希望手机、其他电脑直接访问，可以使用 Quick Tunnel 把本机服务暴露成临时 HTTPS 地址，不需要公网 IP、不需要改代码。

前提：

- MySQL 已启动，`backend/.env` 可用
- 已安装 `cloudflared`（没有的话执行 `scripts/install_cloudflared.sh`）
- 8000 和 8080 端口未被占用（先停掉开发用的 uvicorn / Vite）

一条命令启动：

```bash
./scripts/start_demo.sh
```

脚本会依次：

1. 启动后端 Uvicorn（127.0.0.1:8000）
2. 执行前端生产构建，并用 Vite Preview 提供静态服务（127.0.0.1:8080）
3. 启动 Cloudflare Quick Tunnel，终端会输出 `https://xxxx.trycloudflare.com` 公网地址

把公网地址发给老师或其他设备访问即可。按 `Ctrl+C` 会同时停止后端、前端和隧道。

只在本地验证、不开隧道：

```bash
./scripts/start_demo.sh --no-tunnel
# 访问 http://127.0.0.1:8080
```

### 手动分终端启动

不想用脚本时，按顺序开三个终端：

**终端 1：后端**

```bash
cd ~/campus_market/backend
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

看到 Uvicorn 启动成功即可，验证：<http://127.0.0.1:8000/api/v1/health>

**终端 2：前端生产预览**

```bash
cd ~/campus_market/frontend
npm run build
npm run preview -- --host 127.0.0.1 --port 8080
```

访问 <http://127.0.0.1:8080>。Preview 已配置代理 `/api`、`/uploads` 到后端，前后端同源。

> 开发调试用 `npm run dev`（5173）；公网演示建议用 Preview（8080），因为 `vite.config.js` 只为 Preview 配置了 `trycloudflare.com` 的 `allowedHosts`。

**终端 3：Cloudflare 隧道**

```bash
~/.local/bin/cloudflared tunnel --url http://127.0.0.1:8080 --no-autoupdate
```

等待终端输出 `https://xxxx.trycloudflare.com`，这个就是公网地址。

如果找不到 cloudflared：

```bash
~/campus_market/scripts/install_cloudflared.sh
# 或者临时加入 PATH
export PATH="$HOME/.local/bin:$PATH"
```

停止：在每个终端按 `Ctrl+C`，建议先停隧道，再停前端和后端。

说明：

- Quick Tunnel 每次启动地址都会变，适合一次性演示
- 图片仍然保存在本机 `backend/static/uploads/`，不会丢失
- 演示结束后一定关闭隧道；链接有效期内任何拿到地址的人都能访问
- 如果提示 `server misbehaving`，是系统 DNS 临时故障，脚本会自动重试；持续失败可执行 `getent hosts api.trycloudflare.com` 检查
- 如果提示 `HTTP 429`，是 Cloudflare 限制了 Quick Tunnel 的创建频率，等待 5～10 分钟后再试
- 隧道默认使用 HTTP/2，避免部分网络环境下 QUIC 握手超时
- 使用的演示账号：`20260000`（超级管理员，密码同号）、`20260001`～`20260003`（学生，密码同号）

## 运行测试

后端提供基于 pytest 的接口自动化测试：

```bash
cd backend
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest -q
```

测试自动创建独立数据库 `CampusMarketTest`，不会影响 `CampusMarket` 演示数据。测试结果与用例明细见 [测试记录.md](测试记录.md)。

## 后续模块顺序

Auth/User（JWT）→ Item（发布/上传/审核）→ Interaction（留言/收藏）→ Order → Admin/举报。
每个模块从 `develop` 拉出 `feature/*` 分支开发，提交信息遵循 `<type>(<scope>): <subject>`。
