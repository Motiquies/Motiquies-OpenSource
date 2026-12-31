from labfilm import lab, still, row


def repair():
    return read("repair")


def portable():
    return read("portable")


def read(k):
    import importlib

    return importlib.import_module("lesson_" + k).book()
