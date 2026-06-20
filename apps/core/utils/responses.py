from typing import Any

from fastapi.responses import JSONResponse

from apps.core.response_models import ApiResponseModel, PaginatedResponseModel
from apps.core.utils.response_code import ResponseCodeEnum


class JsonResponse:
    def __init__(self):
        self._data = None
        self._code = None
        self._msg = None
        self._status_code = None
        self._error_code = None
        self._table_data = {}

    def set_body(self, body):
        self._data = body
        return self

    def set_data(self, data):
        return self.set_body(data)

    def set_msg(self, msg):
        self._msg = msg
        return self

    def set_status_code(self, status_code):
        self._status_code = status_code
        return self

    def set_error_code(self, error_code):
        self._error_code = error_code
        return self

    def set_response_code_enum(self, code):
        self._set_code(code)
        return self

    def set_table(self, pages, items=None):
        self.set_body(pages.items if items is None else items)
        return self.set_pagination(pages.total, pages.page, pages.per_page)

    def set_pagination(self, total, page, per_page):
        self._table_data.update(
            {
                "total": total,
                "page": page,
                "per_page": per_page,
            }
        )
        return self

    def set_table_info(self, pages):
        return self.set_pagination(pages.total, pages.page, pages.per_page)

    def ok(self):
        self._set_code(ResponseCodeEnum.ok)
        return self._res_result()

    def not_found(self):
        self._set_code(ResponseCodeEnum.not_found)
        return self._res_result()

    def forbid(self):
        self._set_code(ResponseCodeEnum.forbid)
        return self._res_result()

    def error(self):
        self._set_code(ResponseCodeEnum.error)
        return self._res_result()

    def failure(self):
        self._set_code(ResponseCodeEnum.failure)
        return self._res_result()

    def jwt_expired(self):
        self._set_code(ResponseCodeEnum.jwt_expired)
        return self._res_result()

    def _set_code(self, code):
        if not self._msg:
            self._msg = code.msg
        if not self._status_code:
            self._status_code = code.status_code
        self._error_code = code.code
        return self

    def _build_payload(self) -> dict[str, Any]:
        if self._table_data:
            payload = PaginatedResponseModel[Any](
                code=self._error_code,
                msg=self._msg,
                data=self._data,
                total=self._table_data["total"],
                page=self._table_data["page"],
                per_page=self._table_data["per_page"],
            )
        else:
            payload = ApiResponseModel[Any](
                code=self._error_code,
                msg=self._msg,
                data=self._data,
            )
        return payload.model_dump()

    def payload(self) -> dict[str, Any]:
        return self._build_payload()

    def _res_result(self):
        return JSONResponse(
            content=self._build_payload(),
            status_code=self._status_code,
        )

    def to_response(self):
        return self._res_result()

    def set_code(self, code):
        self._set_code(code)
        return self._res_result()
