/*
 * Windows API Tracer - Logs calls to key APIs
 */
const APIS = {
    "kernel32.dll": [
        "CreateFileW", "ReadFile", "WriteFile",
        "VirtualAlloc", "VirtualProtect", "VirtualFree",
        "LoadLibraryW", "GetProcAddress",
        "CreateProcessW", "OpenProcess"
    ],
    "user32.dll": [
        "GetAsyncKeyState", "GetKeyState", "SetWindowsHookExW",
        "GetCursorPos", "SetCursorPos"
    ],
    "advapi32.dll": ["RegOpenKeyExW", "RegQueryValueExW"]
};

Object.keys(APIS).forEach(dll => {
    const mod = Process.findModuleByName(dll);
    if (!mod) return;
    APIS[dll].forEach(fn => {
        const addr = mod.findExportByName(fn);
        if (!addr) return;
        Interceptor.attach(addr, {
            onEnter(args) {
                send({
                    type: "api",
                    dll: dll,
                    fn: fn,
                    args: [args[0].toString(), args[1].toString()],
                    ts: Date.now()
                });
            }
        });
    });
});
