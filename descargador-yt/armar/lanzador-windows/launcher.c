/* Descargador YT.exe: abre la app (Python portátil que está en la carpeta "app"). */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <wchar.h>

#define TITLE L"Descargador YT"

static void aviso(const wchar_t *msg) { MessageBoxW(NULL, msg, TITLE, MB_OK | MB_ICONWARNING); }

int WINAPI wWinMain(HINSTANCE inst, HINSTANCE prev, PWSTR args, int show) {
    (void)inst; (void)prev; (void)args; (void)show;
    wchar_t dir[32768], app[32768], pyw[32768], script[32768], cmd[32768 * 2 + 64];
    DWORD n = GetModuleFileNameW(NULL, dir, 32768);
    if (n == 0 || n >= 32768) { aviso(L"No pude ver en qué carpeta estoy."); return 1; }
    wchar_t *slash = wcsrchr(dir, L'\\');
    if (slash) *slash = 0;

    _snwprintf(app, 32768, L"%ls\\app", dir);
    _snwprintf(pyw, 32768, L"%ls\\runtime\\pythonw.exe", app);
    _snwprintf(script, 32768, L"%ls\\descargador.py", app);

    if (GetFileAttributesW(pyw) == INVALID_FILE_ATTRIBUTES || GetFileAttributesW(script) == INVALID_FILE_ATTRIBUTES) {
        aviso(L"Falta la carpeta \"app\" al lado de este programa.\n\n"
              L"Si lo abriste desde adentro del .zip: primero hacé clic derecho en el .zip, "
              L"elegí \"Extraer todo...\" y abrí \"Descargador YT.exe\" desde la carpeta que se crea.\n\n"
              L"Si moviste el programa, dejalo siempre junto con la carpeta \"app\".");
        return 1;
    }

    _snwprintf(cmd, sizeof(cmd) / sizeof(cmd[0]), L"\"%ls\" -E -s -X utf8 \"%ls\"", pyw, script);
    STARTUPINFOW si; PROCESS_INFORMATION pi;
    ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
    ZeroMemory(&pi, sizeof(pi));
    if (!CreateProcessW(pyw, cmd, NULL, NULL, FALSE, 0, NULL, app, &si, &pi)) {
        wchar_t msg[512];
        _snwprintf(msg, 512, L"No se pudo abrir el Descargador (error %lu).\n\n"
                   L"Si el antivirus lo bloqueó, permitilo y probá de nuevo.", GetLastError());
        aviso(msg);
        return 1;
    }
    /* Si Python se cierra enseguida (algo falló al arrancar), avisamos. */
    if (WaitForSingleObject(pi.hProcess, 4000) == WAIT_OBJECT_0) {
        DWORD code = 0;
        GetExitCodeProcess(pi.hProcess, &code);
        if (code != 0) {
            wchar_t msg[512];
            _snwprintf(msg, 512, L"El Descargador se cerró al arrancar (código %lu).\n\n"
                       L"Probá descomprimir de nuevo el .zip en otra carpeta (por ejemplo, Documentos).", code);
            aviso(msg);
        }
    }
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return 0;
}
