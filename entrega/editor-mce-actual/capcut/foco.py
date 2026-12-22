"""Seguridad del robot (Alex 2026-12-11): el robot NUNCA toca teclado ni mouse si CapCut no esta al frente.
El 12-11 un Esc a ciegas le llego a VS Code y corto la sesion de Claude: esto lo impide."""
import ctypes, os, time
from ctypes import wintypes

_u32 = ctypes.windll.user32
_k32 = ctypes.windll.kernel32


def _exe_de_ventana(hwnd):
    pid = wintypes.DWORD()
    _u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    h = _k32.OpenProcess(0x1000, False, pid.value)          # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        n = wintypes.DWORD(1024)
        _k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n))
        return os.path.basename(buf.value).lower()
    finally:
        _k32.CloseHandle(h)


CAPCUT_EXES = ("capcut.exe", "vedetector.exe")   # vedetector = la "Prueba del entorno" de CapCut


def capcut_esta_al_frente():
    return _exe_de_ventana(_u32.GetForegroundWindow()) in CAPCUT_EXES


def capcut_al_frente(intentos=4):
    """Trae una ventana de CapCut al frente y la maximiza. True solo si quedo al frente de verdad."""
    from pywinauto import Desktop
    for _ in range(intentos):
        if capcut_esta_al_frente():
            return True
        for w in Desktop(backend="uia").windows():
            try:
                if _exe_de_ventana(w.handle) not in CAPCUT_EXES or not w.is_visible():
                    continue
                if _exe_de_ventana(w.handle) == "capcut.exe":
                    try:
                        w.restore(); w.maximize()
                    except Exception:
                        pass
                w.set_focus()
                break
            except Exception:
                continue
        time.sleep(1)
    return capcut_esta_al_frente()


class NoEstaAlFrente(RuntimeError):
    pass


def asegurar():
    """Llamar ANTES de cada clic o tecla. Si CapCut no queda al frente, frena el robot (no toca otra ventana)."""
    if not capcut_al_frente():
        raise NoEstaAlFrente("CapCut no esta al frente: el robot se frena para no tocar otra ventana")


def clic(x, y):
    import pyautogui
    asegurar()
    pyautogui.click(x, y)


def tecla(*teclas):
    import pyautogui
    asegurar()
    if len(teclas) == 1:
        pyautogui.press(teclas[0])
    else:
        pyautogui.hotkey(*teclas)


if __name__ == "__main__":
    print("al frente:", capcut_esta_al_frente())
