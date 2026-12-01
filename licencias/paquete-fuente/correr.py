"""Lanzador del motor compilado: correr.py <modulo> [argumentos]  (ej.: correr.py recepcion /ruta/trabajo)"""
import importlib, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin"))
nombre = sys.argv[1]
sys.argv = [nombre + ".py"] + sys.argv[2:]
importlib.import_module(nombre)
