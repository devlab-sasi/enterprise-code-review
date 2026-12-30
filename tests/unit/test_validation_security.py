from dataclasses import dataclass
from unittest.mock import Mock, patch

import pytest

from services.validation_service import ValidationService


@dataclass
class FakeCommandResult:
    success: bool = True
    exit_code: int = 0
    duration_ms: int = 1


def create_adapter():

    adapter = Mock()

    adapter.check_formatting.return_value = FakeCommandResult()
    adapter.lint.return_value = FakeCommandResult()
    adapter.test.return_value = FakeCommandResult()
    adapter.build.return_value = FakeCommandResult()
    adapter.type_check.return_value = FakeCommandResult()

    return adapter


def test_missing_operation_approval_is_blocked(tmp_path):

    service = ValidationService()

    with patch("services.validation_service.AdapterFactory.create") as factory:

        with pytest.raises(
            PermissionError,
            match="Explicit operation approval",
        ):

            service.validate(
                workspace=tmp_path,
                language="python",
            )

        factory.assert_not_called()


def test_unapproved_operations_are_not_executed(tmp_path):

    adapter = create_adapter()

    with patch(
        "services.validation_service.AdapterFactory.create",
        return_value=adapter,
    ):

        result = ValidationService().validate(
            workspace=tmp_path,
            language="python",
            allowed_operations={"lint"},
        )

    adapter.lint.assert_called_once_with(tmp_path)

    adapter.check_formatting.assert_not_called()
    adapter.test.assert_not_called()
    adapter.build.assert_not_called()
    adapter.type_check.assert_not_called()

    assert result["status"] == "blocked"

    assert result["results"]["lint"]["status"] == "passed"

    assert result["results"]["test"]["status"] == "blocked"


def test_callbacks_execute_in_correct_order(tmp_path):

    adapter = create_adapter()

    events = []

    def lint(workspace):

        events.append("execute:lint")

        return FakeCommandResult()

    adapter.lint.side_effect = lint

    def before(name):

        events.append(f"before:{name}")

    def after(name):

        events.append(f"after:{name}")

    with patch(
        "services.validation_service.AdapterFactory.create",
        return_value=adapter,
    ):

        ValidationService().validate(
            workspace=tmp_path,
            language="python",
            allowed_operations={"lint"},
            before_operation=before,
            after_operation=after,
        )

    assert events == [
        "before:lint",
        "execute:lint",
        "after:lint",
    ]


def test_scope_failure_stops_remaining_operations(tmp_path):

    adapter = create_adapter()

    def after(name):

        raise PermissionError("Unauthorized workspace changes detected.")

    with patch(
        "services.validation_service.AdapterFactory.create",
        return_value=adapter,
    ):

        with pytest.raises(
            PermissionError,
            match="Unauthorized workspace changes",
        ):

            ValidationService().validate(
                workspace=tmp_path,
                language="python",
                allowed_operations={
                    "check_formatting",
                    "lint",
                    "test",
                },
                after_operation=after,
            )

    adapter.check_formatting.assert_called_once()

    adapter.lint.assert_not_called()

    adapter.test.assert_not_called()


def test_post_check_runs_when_operation_raises(tmp_path):

    adapter = create_adapter()

    adapter.lint.side_effect = RuntimeError("Command execution failed.")

    after = Mock()

    with patch(
        "services.validation_service.AdapterFactory.create",
        return_value=adapter,
    ):

        result = ValidationService().validate(
            workspace=tmp_path,
            language="python",
            allowed_operations={"lint"},
            after_operation=after,
        )

    after.assert_called_once_with("lint")

    assert result["results"]["lint"]["status"] == "blocked"


def test_csharp_requires_build_approval(tmp_path):

    adapter = create_adapter()

    with patch(
        "services.validation_service.AdapterFactory.create",
        return_value=adapter,
    ):

        result = ValidationService().validate(
            workspace=tmp_path,
            language="csharp",
            manifest=tmp_path / "PaymentApi.csproj",
            allowed_operations={
                "check_formatting",
                "lint",
                "test",
            },
        )

    adapter.build.assert_not_called()

    assert result["results"]["build"]["status"] == "blocked"

    assert result["status"] == "blocked"


def test_typescript_requires_type_check_approval(tmp_path):

    adapter = create_adapter()

    with patch(
        "services.validation_service.AdapterFactory.create",
        return_value=adapter,
    ):

        result = ValidationService().validate(
            workspace=tmp_path,
            language="typescript",
            manifest=tmp_path / "package.json",
            allowed_operations={
                "check_formatting",
                "lint",
                "test",
            },
        )

    adapter.type_check.assert_not_called()

    assert result["results"]["type_check"]["status"] == "blocked"

    assert result["status"] == "blocked"
