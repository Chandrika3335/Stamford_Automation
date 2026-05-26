"""
Raspberry Pi boot-recovery strap helper.

Direct port of the CP2112 reference (boot_rcvry_strap_settings.py) to drive
the DUT straps from Pi BCM GPIOs.

Pin map (BCM):
    BL1 strap : GPIO 17
    BL2 strap : GPIO 27
    PE strap  : GPIO 25
"""

import allure
import RPi.GPIO as GPIO

from common.logger import get_logger


@allure.step("Apply boot-recovery strap setting")
def boot_rcvry_strap_settings(st):
    boot_rcvry_bl1_strap = 17
    boot_rcvry_bl2_strap = 27
    pe_mode_strap        = 25

    msg = get_logger()

    def _log(text):
        if msg:
            msg.info(text)
        else:
            print(text)

    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    GPIO.setup(boot_rcvry_bl1_strap, GPIO.OUT)
    GPIO.setup(boot_rcvry_bl2_strap, GPIO.OUT)
    GPIO.setup(pe_mode_strap, GPIO.OUT)

    if st == 'BL1':
        GPIO.output(boot_rcvry_bl1_strap, GPIO.LOW)
        GPIO.output(boot_rcvry_bl2_strap, GPIO.HIGH)
        GPIO.output(pe_mode_strap, GPIO.LOW)
        _log('Entering to BL1 Disaster Recovery')
    elif st == 'BL2':
        GPIO.output(boot_rcvry_bl1_strap, GPIO.HIGH)
        GPIO.output(boot_rcvry_bl2_strap, GPIO.LOW)
        GPIO.output(pe_mode_strap, GPIO.HIGH)
        _log('Entering to BL2 Disaster Recovery')
    elif st == 'MF':
        GPIO.output(boot_rcvry_bl1_strap, GPIO.HIGH)
        GPIO.output(boot_rcvry_bl2_strap, GPIO.HIGH)
        GPIO.output(pe_mode_strap, GPIO.HIGH)
        _log('Entering Main FW')
    else:
        GPIO.output(pe_mode_strap, GPIO.HIGH)
        GPIO.output(boot_rcvry_bl1_strap, GPIO.LOW)
        GPIO.output(boot_rcvry_bl2_strap, GPIO.LOW)
        _log('Entering into PE Mode')
