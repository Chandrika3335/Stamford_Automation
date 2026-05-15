'''
from common.logger import get_logger

def log_step(step_no, step_text):
    msg = get_logger()
    text = f"Step-{step_no}: {step_text}"
    if msg:
        msg.info(text)
    else:
        print(text)

'''


from common.logger import get_logger
import allure

def log_step(step_no, step_text):
    msg = get_logger()
    text = f"Step-{step_no}: {step_text}"
    if msg:
        msg.info(text)
    else:
        print(text)

def log_test_steps(steps):
    msg = get_logger()
    text = "TESTSTEPS:\n" + "\n".join([f"{i}. {step}" for i, step in enumerate(steps, start=1)])

    if msg:
        for line in text.splitlines():
            msg.info(line)
    else:
        print(text)

    allure.attach(text, name="TESTSTEPS", attachment_type=allure.attachment_type.TEXT)


def log_pass(message):
    msg = get_logger()
    text = f"PASS: {message}"
    if msg:
        msg.info(text)
    else:
        print(text)
