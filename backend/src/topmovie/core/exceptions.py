class AppException(Exception):
    """业务异常：由全局异常处理器统一转成标准响应。"""

    def __init__(self, code: int = 400, msg: str = "业务处理失败", data=None):
        self.code = code
        self.msg = msg
        self.data = data
        super().__init__(msg)
