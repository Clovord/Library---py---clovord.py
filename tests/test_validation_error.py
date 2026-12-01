from __future__ import annotations

import pytest

from clovord.errors import (
    FieldError,
    HTTPError,
    ValidationError,
    flatten_form_errors,
    format_validation_message,
    raise_from_api_error,
)


def test_flatten_form_errors_nested_tree() -> None:
    fields = flatten_form_errors(
        {
            "body": {
                "limit": {
                    "code": "BASE_TYPE_MISMATCH",
                    "code_message": "Value must be from type STRING",
                },
                "name": {
                    "code": "BASE_TYPE_REQUIRED",
                    "code_message": "This field is required",
                },
                "activities": {
                    "0": {
                        "platform": {
                            "code": "BASE_TYPE_CHOICES",
                            "code_message": "Value must be one of (desktop, android, ios)",
                        }
                    }
                },
            }
        }
    )
    by_path = {field.path: field for field in fields}
    assert by_path["body.limit"].code == "BASE_TYPE_MISMATCH"
    assert by_path["body.name"].message == "This field is required"
    assert by_path["body.activities.0.platform"].code == "BASE_TYPE_CHOICES"


def test_flatten_form_errors_supports_errors_list() -> None:
    fields = flatten_form_errors(
        {
            "body": {
                "email": {
                    "_errors": [
                        {"code": "BASE_TYPE_REQUIRED", "code_message": "This field is required"},
                        {"code": "BASE_TYPE_INVALID", "code_message": "Value is invalid"},
                    ]
                }
            }
        }
    )
    assert [field.code for field in fields] == ["BASE_TYPE_REQUIRED", "BASE_TYPE_INVALID"]
    assert fields[0].path == "body.email"


def test_raise_from_api_error_validation() -> None:
    payload = {
        "request": {"id": "1"},
        "status": {
            "http": {"code": 400, "message": "Bad Request"},
            "code": 400144,
            "code_message": "Invalid Form Body",
        },
        "errors": {
            "body": {
                "limit": {
                    "code": "BASE_TYPE_MISMATCH",
                    "code_message": "Value must be from type STRING",
                }
            }
        },
    }
    with pytest.raises(ValidationError) as raised:
        raise_from_api_error(
            http_status=400,
            reason="Bad Request",
            text="{}",
            payload=payload,
        )
    err = raised.value
    assert len(err.fields) == 1
    assert err.fields[0].path == "body.limit"
    assert err.fields[0].code == "BASE_TYPE_MISMATCH"
    assert "Value must be from type STRING" in str(err)


def test_raise_from_api_error_generic_http() -> None:
    payload = {
        "status": {"code": 404042, "code_message": "Unknown Application"},
        "errors": {"application_id": "1"},
    }
    with pytest.raises(HTTPError) as raised:
        raise_from_api_error(
            http_status=404,
            reason="Not Found",
            text="{}",
            payload=payload,
        )
    err = raised.value
    assert err.api_code == 404042
    assert "Unknown Application" in str(err)


def test_format_validation_message() -> None:
    message = format_validation_message(
        "Invalid Form Body",
        [FieldError("body.name", "BASE_TYPE_REQUIRED", "This field is required")],
    )
    assert message == "Invalid Form Body: body.name: This field is required (BASE_TYPE_REQUIRED)"
