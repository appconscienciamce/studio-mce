import cv2, numpy as np, pyautogui, os
AQUI = os.path.dirname(os.path.abspath(__file__))
def buscar(nombre, umbral=0.8):
    """Devuelve (x, y) del centro del boton en pantalla o None"""
    pant = cv2.cvtColor(np.array(pyautogui.screenshot()), cv2.COLOR_RGB2GRAY)
    pl = cv2.imread(os.path.join(AQUI, "plantillas", nombre), cv2.IMREAD_GRAYSCALE)
    r = cv2.matchTemplate(pant, pl, cv2.TM_CCOEFF_NORMED)
    _, v, _, p = cv2.minMaxLoc(r)
    return (p[0] + pl.shape[1] // 2, p[1] + pl.shape[0] // 2, round(v, 3)) if v >= umbral else None
