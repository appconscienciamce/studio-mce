import os, sys, pathlib
R = pathlib.Path(sys.argv[1]); os.chdir(R)
os.environ.update(PYTHONUTF8="1", EDITOR_HOST="127.0.0.1:8811", EDITOR_PORT="8811", HF_HOME=str(R/"modelos"))
os.environ["PATH"] = str(R/"bin") + os.pathsep + os.environ["PATH"]
sys.path.insert(0, str(R/"opt"/"editor-consciente"))
import servidor; servidor.main()
