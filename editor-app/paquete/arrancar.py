"""Arranca Tu Editor Consciente en el servidor del cliente (el servidor y la licencia van compilados en app/)."""
import os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "app"))
os.environ.setdefault("EDITOR_BASE", AQUI)
import servidor  # noqa: E402

servidor.main()
