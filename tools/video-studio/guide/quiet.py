"""CPU-only local processing. No window, idle priority, no local or internet listeners."""

import subprocess, os, sys

os.environ.update(
    OMP_NUM_THREADS="1",
    OPENBLAS_NUM_THREADS="1",
    NUMEXPR_NUM_THREADS="1",
    MKL_NUM_THREADS="1",
    OPENCV_FFMPEG_THREADS="2",
)


def quiet():
    if sys.platform != "win32":
        return
    if getattr(subprocess, "_silent_child", False):
        return
    import ctypes as ct

    api = ct.windll.kernel32
    api.GetCurrentProcess.restype = ct.c_void_p
    h = ct.c_void_p(api.GetCurrentProcess())
    if not api.SetPriorityClass(h, 0x40):
        raise ct.WinError()

    class QuietProcess(subprocess.Popen):
        def __init__(self, *args, **kw):
            kw["creationflags"] = (
                kw.get("creationflags", 0)
                | subprocess.CREATE_NO_WINDOW
                | subprocess.IDLE_PRIORITY_CLASS
            )
            super().__init__(*args, **kw)

    subprocess.Popen = QuietProcess
    subprocess._silent_child = True


quiet()
if __name__ == "__main__":
    import runpy

    name = sys.argv[1]
    sys.argv = sys.argv[1:]
    runpy.run_path(name, run_name="__main__")
