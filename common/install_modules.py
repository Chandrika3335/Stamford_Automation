import os
import subprocess
import pkg_resources
import sys

def modules_install():
    required = {'pytest', 'pyyaml', 'allure-pytest', 'xml-python', 'importlib', 'tkinter','PyYAML','rpyc', 'pyserial'}
    installed = {pkg.key for pkg in pkg_resources.working_set}
    missing = required - installed
    for mod in missing:
        p_ver = sys.executable
        if mod == "tkinter":
            res = subprocess.getoutput("apt-get -y install python3-tk")
        else:
            res = subprocess.getoutput(f"{p_ver} -m pip install {mod}")
        print(res)

def main():
    modules_install()

if __name__ == "__main__" :
    main()
