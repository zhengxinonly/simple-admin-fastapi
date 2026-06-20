from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError

from apps.core.utils.response_code import ResponseCodeEnum
from apps.core.utils.responses import JsonResponse


class AppException(Exception):
    def __init__(
        self,
        message: str,
        *,
        code_enum: ResponseCodeEnum = ResponseCodeEnum.failure,
        status_code: int | None = None,
        data=None,
        headers: dict[str, str] | None = None,
    ):
        self.message = message
        self.code_enum = code_enum
        self.status_code = status_code or code_enum.status_code
        self.data = data
        self.headers = headers or {}
        super().__init__(message)


def bad_request(message: str, *, data=None) -> AppException:
    return AppException(
        message,
        code_enum=ResponseCodeEnum.failure,
        status_code=400,
        data=data,
    )


def not_found(message: str, *, data=None) -> AppException:
    return AppException(
        message,
        code_enum=ResponseCodeEnum.not_found,
        status_code=404,
        data=data,
    )


def forbidden(message: str, *, data=None) -> AppException:
    return AppException(
        message,
        code_enum=ResponseCodeEnum.forbid,
        status_code=403,
        data=data,
    )


def unauthorized(
    message: str,
    *,
    data=None,
    headers: dict[str, str] | None = None,
) -> AppException:
    return AppException(
        message,
        code_enum=ResponseCodeEnum.SESSION_ERR,
        status_code=401,
        data=data,
        headers=headers,
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def handle_app_exception(_: Request, exc: AppException):
        response = (
            JsonResponse()
            .set_status_code(exc.status_code)
            .set_response_code_enum(exc.code_enum)
            .set_msg(exc.message)
            .set_body(exc.data)
            .to_response()
        )
        for key, value in exc.headers.items():
            response.headers[key] = value
        return response

    @app.exception_handler(HTTPException)
    async def handle_http_exception(_: Request, exc: HTTPException):
        code_enum = (
            ResponseCodeEnum.SESSION_ERR
            if exc.status_code == 401
            else ResponseCodeEnum.not_found
            if exc.status_code == 404
            else ResponseCodeEnum.forbid
            if exc.status_code == 403
            else ResponseCodeEnum.failure
        )
        response = (
            JsonResponse()
            .set_status_code(exc.status_code)
            .set_response_code_enum(code_enum)
            .set_msg(str(exc.detail))
            .to_response()
        )
        for key, value in (exc.headers or {}).items():
            response.headers[key] = value
        return response

    @app.exception_handler(RequestValidationError)
    async def handle_validation_exception(_: Request, exc: RequestValidationError):
        first_error = exc.errors()[0] if exc.errors() else {}
        message = first_error.get("msg", "请求参数校验失败")
        return (
            JsonResponse()
            .set_status_code(422)
            .set_response_code_enum(ResponseCodeEnum.necessary_param_err)
            .set_msg(message)
            .set_body({"errors": exc.errors()})
            .to_response()
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(_: Request, exc: Exception):
        return (
            JsonResponse()
            .set_status_code(500)
            .set_response_code_enum(ResponseCodeEnum.SERVER_ERR)
            .set_msg("服务器异常")
            .set_body({"detail": str(exc)})
            .to_response()
        )
