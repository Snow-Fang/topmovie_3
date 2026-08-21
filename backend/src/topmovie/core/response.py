def ok(data=None, msg: str = "success", code: int = 0) -> dict:
    """统一成功响应。"""
    return {"code": code, "msg": msg, "data": data}


def fail(code: int, msg: str, data=None) -> dict:
    """统一失败响应。"""
    return {"code": code, "msg": msg, "data": data}
