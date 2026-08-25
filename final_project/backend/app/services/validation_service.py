from typing import Any


def _condition_met(field: Any, answers: dict) -> bool:
    logic = getattr(field, "conditional_logic", None)

    if not logic:
        return True

    depends_on_field_id = logic.get("depends_on_field_id")
    operator = logic.get("operator")
    expected_value = logic.get("value")

    if not depends_on_field_id or not operator:
        return True

    actual_value = answers.get(str(depends_on_field_id))

    if actual_value is None:
        return False

    actual_value = str(actual_value)
    expected_value = str(expected_value)

    if operator == "equals":
        return actual_value == expected_value

    if operator == "not_equals":
        return actual_value != expected_value

    if operator == "contains":
        return expected_value in actual_value

    if operator == "greater_than":
        try:
            return float(actual_value) > float(expected_value)
        except (ValueError, TypeError):
            return False

    if operator == "less_than":
        try:
            return float(actual_value) < float(expected_value)
        except (ValueError, TypeError):
            return False

    return True


def _build_answers_dict(answers) -> dict:
    """
    Convert submitted answers into:

    {
        "field_uuid": "submitted value"
    }

    Supports both dictionaries and Pydantic objects.
    """

    result = {}

    if not answers:
        return result

    for answer in answers:

        # Pydantic model / normal object
        field_id = getattr(answer, "field_id", None)
        value = getattr(answer, "value", None)

        # Dictionary
        if field_id is None and isinstance(answer, dict):
            field_id = answer.get("field_id")
            value = answer.get("value")

        if field_id is not None:
            result[str(field_id)] = value

    return result


def validate_answers(fields, answers):
    """
    Validate submitted answers against form fields.

    Returns a list of validation errors.
    """

    errors = []

    answers_by_field = _build_answers_dict(answers)

    for field in fields:

        field_id = str(getattr(field, "id", ""))

        # Conditional fields
        if not _condition_met(field, answers_by_field):
            continue

        value = answers_by_field.get(field_id)

        is_required = getattr(field, "is_required", False)

        # Required field
        if is_required:

            if value is None or str(value).strip() == "":
                label = getattr(field, "label", "This field")

                errors.append(
                    f"{label} is required"
                )

                continue

        # Optional empty field
        if value is None or str(value).strip() == "":
            continue

        field_type = getattr(field, "field_type", None)

        if hasattr(field_type, "value"):
            field_type = field_type.value

        field_type = str(field_type)

        value_string = str(value)

        # -----------------------------------------
        # EMAIL
        # -----------------------------------------

        if field_type == "email":

            if (
                "@" not in value_string
                or "." not in value_string.split("@")[-1]
            ):
                label = getattr(field, "label", "Email")

                errors.append(
                    f"{label} must be a valid email address"
                )

        # -----------------------------------------
        # NUMBER
        # -----------------------------------------

        elif field_type == "number":

            try:
                float(value_string)

            except (ValueError, TypeError):

                label = getattr(field, "label", "Number")

                errors.append(
                    f"{label} must be a valid number"
                )

        # -----------------------------------------
        # VALIDATION RULES
        # -----------------------------------------

        validation_rules = getattr(
            field,
            "validation_rules",
            None,
        )

        if not validation_rules:
            continue

        # Minimum length
        min_length = validation_rules.get("min_length")

        if min_length is not None:

            if len(value_string) < int(min_length):

                label = getattr(
                    field,
                    "label",
                    "Field",
                )

                errors.append(
                    f"{label} must be at least "
                    f"{min_length} characters"
                )

        # Maximum length
        max_length = validation_rules.get("max_length")

        if max_length is not None:

            if len(value_string) > int(max_length):

                label = getattr(
                    field,
                    "label",
                    "Field",
                )

                errors.append(
                    f"{label} must not exceed "
                    f"{max_length} characters"
                )

        # Minimum number
        min_value = validation_rules.get("min")

        if (
            min_value is not None
            and field_type == "number"
        ):

            try:

                if float(value_string) < float(min_value):

                    label = getattr(
                        field,
                        "label",
                        "Field",
                    )

                    errors.append(
                        f"{label} must be at least "
                        f"{min_value}"
                    )

            except (ValueError, TypeError):
                pass

        # Maximum number
        max_value = validation_rules.get("max")

        if (
            max_value is not None
            and field_type == "number"
        ):

            try:

                if float(value_string) > float(max_value):

                    label = getattr(
                        field,
                        "label",
                        "Field",
                    )

                    errors.append(
                        f"{label} must not exceed "
                        f"{max_value}"
                    )

            except (ValueError, TypeError):
                pass

    return errors