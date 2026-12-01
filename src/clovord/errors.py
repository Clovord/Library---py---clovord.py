from __future__ import annotations

from typing import Any, NoReturn


class Error(Exception):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(f"[{self.code}] {self.message}")

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"


class HTTPError(Error):
    def __init__(
        self,
        message: str,
        *,
        http_status: int | None = None,
        api_code: int | str | None = None,
        payload: dict[str, Any] | None = None,
    ) -> None:
        self.http_status = http_status
        self.api_code = api_code
        self.payload = payload or {}
        super().__init__("CLOVORD_HTTP_ERROR", message)


class FieldError:
    def __init__(self, path: str, code: str, message: str) -> None:
        self.path = path
        self.code = code
        self.message = message

    def __repr__(self) -> str:
        return f"FieldError(path={self.path!r}, code={self.code!r}, message={self.message!r})"

    def __str__(self) -> str:
        if self.message:
            return f"{self.path}: {self.message} ({self.code})"
        return f"{self.path}: {self.code}"


class ValidationError(Error):
    def __init__(
        self,
        message: str,
        *,
        fields: list[FieldError] | None = None,
        errors: dict[str, Any] | None = None,
    ) -> None:
        self.fields = list(fields or [])
        self.errors = errors or {}
        super().__init__("CLOVORD_VALIDATION_ERROR", message)


class InvalidTokenError(Error):
    def __init__(self, message: str = "Invalid token") -> None:
        super().__init__("CLOVORD_INVALID_TOKEN", message)


class GatewayDisconnectedError(Error):
    def __init__(self, message: str = "Gateway disconnected") -> None:
        super().__init__("CLOVORD_GATEWAY_DISCONNECTED", message)


class ExtensionError(Error):
    def __init__(self, message: str) -> None:
        super().__init__("CLOVORD_EXTENSION_ERROR", message)


def _is_form_error_leaf(value: Any) -> bool:
    if not isinstance(value, dict):
        return False
    if "code" not in value:
        return False
    nested = any(isinstance(item, (dict, list)) for key, item in value.items() if key not in {"code", "code_message"})
    return not nested


def _walk_form_errors(node: Any, path_parts: list[str], out: list[FieldError]) -> None:
    if not isinstance(node, dict):
        return

    raw_errors = node.get("_errors")
    if isinstance(raw_errors, list):
        joined = ".".join(path_parts) if path_parts else "body"
        for entry in raw_errors:
            if not isinstance(entry, dict) or entry.get("code") is None:
                continue
            out.append(
                FieldError(
                    path=joined,
                    code=str(entry.get("code")),
                    message=str(entry.get("code_message") or ""),
                )
            )
        for key, value in node.items():
            if key == "_errors":
                continue
            if isinstance(value, dict):
                _walk_form_errors(value, path_parts + [str(key)], out)
        return

    if _is_form_error_leaf(node):
        joined = ".".join(path_parts) if path_parts else "body"
        out.append(
            FieldError(
                path=joined,
                code=str(node.get("code")),
                message=str(node.get("code_message") or ""),
            )
        )
        return

    for key, value in node.items():
        if isinstance(value, dict):
            _walk_form_errors(value, path_parts + [str(key)], out)


def flatten_form_errors(errors: Any) -> list[FieldError]:
    fields: list[FieldError] = []
    if isinstance(errors, dict):
        _walk_form_errors(errors, [], fields)
    return fields


def format_validation_message(status_message: str | None, fields: list[FieldError]) -> str:
    base = (status_message or "Invalid Form Body").strip() or "Invalid Form Body"
    if not fields:
        return base
    details = "; ".join(str(field) for field in fields)
    return f"{base}: {details}"


def raise_from_api_error(
    *,
    http_status: int,
    reason: str | None,
    text: str,
    payload: dict[str, Any] | None,
) -> NoReturn:
    body = payload if isinstance(payload, dict) else {}
    status = body.get("status") if isinstance(body.get("status"), dict) else {}
    api_code = status.get("code")
    status_message = status.get("code_message")
    errors = body.get("errors") if isinstance(body.get("errors"), dict) else {}

    try:
        api_code_int = int(api_code) if api_code is not None else None
    except (TypeError, ValueError):
        api_code_int = None

    if api_code_int == 400144 or (
        http_status == 400
        and isinstance(errors, dict)
        and errors
        and flatten_form_errors(errors)
    ):
        fields = flatten_form_errors(errors)
        message = format_validation_message(
            str(status_message) if status_message is not None else "Invalid Form Body",
            fields,
        )
        raise ValidationError(
            message,
            fields=fields,
            errors=errors,
        )

    if status_message is not None or api_code is not None:
        parts = [str(http_status)]
        if reason:
            parts.append(str(reason))
        detail = str(status_message or text or "Request failed")
        if api_code is not None:
            detail = f"{api_code} {detail}".strip()
        raise HTTPError(
            f"{' '.join(parts)}: {detail}",
            http_status=http_status,
            api_code=api_code,
            payload=body,
        )

    raise HTTPError(
        f"{http_status} {reason or 'Error'}: {text}",
        http_status=http_status,
        payload=body,
    )
