import re
import pytest
import allure

def validate_output(actual,expected,comment=""):
    for oper in ["==", "!=", ">=", "<=", ">", "<"]:
        if oper in expected:
            value = expected.split(oper)[1].strip()
    match = re.search(r"(!=|==|>=|<=|>|<)", expected)
    if match:
        matched = match.group(1)
    value =  f"{value!r}"
    actual = f"{str(actual).strip()!r}"
    with allure.step("verification Status:{}"):
        if (matched == "=="):
            if (actual.lower() != value.lower()):
                allure.attach(value, "Result.log", allure.attachment_type.TEXT)
                pytest.fail(comment, pytrace=True)
            else:
                return True
        elif (matched == "!="):
            if (actual.lower() != value.lower()):
                return True
            else:
                allure.attach(value, "Result.log", allure.attachment_type.TEXT)
                pytest.fail(comment, pytrace=True)
        elif (matched == "<"):
            if (actual.lower() < value.lower()):
                return True
            else:
                allure.attach(value, "Result.log", allure.attachment_type.TEXT)
                pytest.fail(comment, pytrace=True)
        elif (matched == ">"):
            if (actual.lower() > value.lower()):
                return True
            else:
                allure.attach(value, "Result.log", allure.attachment_type.TEXT)
                pytest.fail(comment, pytrace=True)
        elif (matched == ">="):
            if (actual.lower() > value.lower()):
                return True
            else:
                allure.attach(value, "Result.log", allure.attachment_type.TEXT)
                pytest.fail(comment, pytrace=True)
        elif (matched == "<="):
            if (actual.lower() > value.lower()):
                return True
            else:
                allure.attach(value, "Result.log", allure.attachment_type.TEXT)
                pytest.fail(comment, pytrace=True)
