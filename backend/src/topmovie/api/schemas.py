from datetime import datetime
from typing import List, Optional

# Pydantic 负责两件事：校验 API 收到的请求数据、规定 API 返回的响应结构
from pydantic import BaseModel, ConfigDict, Field

# 公共字段：创建和更新接口都会继承这些字段与校验规则
class MovieBase(BaseModel):
    """电影基础模型类，包含电影的基本信息"""
    title: str = Field(..., max_length=255, description="电影标题")
    director: str = Field(..., max_length=100, description="导演")
    genre: str = Field(..., max_length=50, description="类型")
    rating: float = Field(..., ge=0, le=10, description="评分，范围0‑10")
    release_year: int = Field(..., ge=1888, le=datetime.now().year, description="上映年份")
    country: Optional[str] = Field(None, max_length=100, description="制片国家/地区")
    budget: Optional[float] = Field(None, ge=0, description="制作成本")
    total_box_office: Optional[float] = Field(None, ge=0, description="总票房")

# 创建电影的请求体：继承 MovieBase，所以五个字段都是必填
class MovieCreate(MovieBase):
    title: str = Field(..., min_length=1, max_length=100)  # 覆盖父类：标题限制 1-100 个字符
    # director/genre/rating/release_year 直接从 MovieBase 继承，保持必填

# 更新电影的请求体：全部字段都可选，实现“只更新传入的字段”
class MovieUpdate(MovieBase):
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    director: Optional[str] = None
    genre: Optional[str] = None
    release_year: Optional[int] = Field(None, ge=1888, le=2100)
    rating: Optional[float] = Field(None, ge=0, le=10)

# 响应模型：FastAPI 按它生成返回的 JSON，并校验返回值
class ActorOut(BaseModel):
    """演员信息响应模型。"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class MovieOut(BaseModel):
    # from_attributes=True 表示可以直接从 SQLAlchemy ORM 对象读取属性
    model_config = ConfigDict(from_attributes=True)  # 关键：支持直接接收SQLAlchemy ORM对象

    id: int
    title: str
    director: str
    genre: str
    rating: float
    release_year: int
    country: Optional[str] = None
    budget: Optional[float] = None
    total_box_office: Optional[float] = None
    actors: List[ActorOut] = Field(default_factory=list)  # 多对多关系：一部电影有多个演员
    created_at: Optional[datetime] = None  # 数据库返回 datetime，所以响应模型也用 datetime

# 分页响应：列表接口不再只返回一个数组，而是带上总数和页码信息
class MoviePage(BaseModel):
    items: List[MovieOut]   # 当前页的电影列表
    total: int              # 符合条件的电影总数
    page: int               # 当前页码
    page_size: int          # 每页条数
    pages: int              # 总页数


class UserCreate(BaseModel):
    """注册请求模型。"""

    username: str = Field(..., min_length=3, max_length=32, description="用户名")
    email: str = Field(..., max_length=128, description="邮箱")
    password: str = Field(..., min_length=6, max_length=64, description="密码")


class UserLogin(BaseModel):
    """登录请求模型。"""

    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class UserOut(BaseModel):
    """用户信息响应模型。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: str
    roles: List[str] = []
    is_active: bool
    created_at: Optional[datetime] = None


class TokenResponse(BaseModel):
    """登录成功后的令牌响应。"""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class RefreshRequest(BaseModel):
    """刷新令牌请求模型。"""

    refresh_token: str = Field(..., description="刷新令牌")


class LogoutRequest(BaseModel):
    """退出登录请求模型，刷新令牌可选。"""

    refresh_token: Optional[str] = Field(None, description="刷新令牌")


class RoleOut(BaseModel):
    """角色信息响应模型。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    description: Optional[str] = None
    rights: List[str] = []


class RightOut(BaseModel):
    """权限信息响应模型。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    description: Optional[str] = None


class UserListItem(BaseModel):
    """管理员视角的用户列表项。"""

    id: int
    username: str
    email: str
    role: str
    roles: List[str] = []
    is_active: bool
    created_at: Optional[datetime] = None


class AssignRolesRequest(BaseModel):
    """给用户分配角色请求模型。"""

    role_ids: List[int] = Field(..., description="角色 ID 列表")


class AssignRightsRequest(BaseModel):
    """给角色分配权限请求模型。"""

    right_ids: List[int] = Field(..., description="权限 ID 列表")
