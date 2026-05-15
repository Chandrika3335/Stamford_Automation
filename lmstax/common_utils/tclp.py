import tkinter

class TclGlobalVariables(object):
    def __init__(self, tclsh):
        self.tclsh = tclsh

    def __setattr__(self, name, value):
        if name == "tclsh":
            object.__setattr__(self, name, value)
        else:
            self.tclsh.call("set", "::" + name, str(value))

    def __getattr__(self, name):
        if name == "tclsh":
            return object.__getattr__(self, name)
        else:
            return self.tclsh.call("set", "::" + name)
