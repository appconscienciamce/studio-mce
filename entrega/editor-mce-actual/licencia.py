"""Studio MCE runs on MCE's servers: access is handled by MCE Business, not by a license.
This stub keeps the editor's imports working and always allows use."""


class Licencia:
    def __init__(self, base, codigo=""):
        self.base, self.codigo = base, codigo

    def ok(self):
        return True, ""

    def vigilar(self):
        return None
