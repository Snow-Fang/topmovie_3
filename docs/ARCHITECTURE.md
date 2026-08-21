# TopMovie 2 架构说明

## 分层职责

```text
api/router      只负责接收 HTTP 请求、参数校验、依赖注入
service         业务编排：登录、缓存失效、审计、事务边界
repository      数据访问：只做查询和写入，不写业务
domain          数据库模型和请求/响应模型
core            配置、安全、统一响应、异常
infra           数据库引擎、Redis 客户端
```

## 认证流程

```text
注册 -> 密码 bcrypt 哈希 -> users 表
登录 -> 校验密码 -> 签发 access token + refresh token
refresh token 存 Redis，access token 存前端
请求 -> Authorization: Bearer <access token>
退出 -> 删除 refresh token，access token 加入黑名单
```

## 权限模型

```text
users ── users_roles ── roles ── roles_rights ── rights
```

- 用户通过角色获得权限，一个用户可以有多个角色
- 接口按权限码校验，例如 `movie:create`、`user:manage`
- 管理员界面可以分配用户角色、分配角色权限
- 权限变更写入审计日志

## Redis 使用场景

| Key | 用途 |
| --- | --- |
| `auth:refresh:{token}` | 刷新令牌，7 天过期 |
| `auth:blacklist:{jti}` | 登出后拉黑访问令牌 |
| `rate:login:{ip}` | 登录限流，每分钟 5 次 |
| `analytics:summary` | 票房分析摘要缓存，5 分钟 |
| `analytics:top:{sort}:{limit}` | Top 榜单缓存，5 分钟 |

Redis 不可用时，系统自动降级为不缓存，登录限流和刷新令牌不会生效，但电影读取和分析功能仍可用。

## 为什么这样设计

- 路由层变薄后，接口改动不影响业务规则
- 仓储层替换数据库方言时，service 不需要改
- Redis 缓存隔离在 service 层，未来加消息队列或分布式锁不会污染路由
- 统一响应和异常处理让前端只解析一种结构
