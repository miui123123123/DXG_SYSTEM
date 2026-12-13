"""DXG Extension - Custom hook"""

HOOK_CODE = '''
const mod = Process.findModuleByName("kernel32.dll");
if (mod) {
    const fn = mod.findExportByName("VirtualAlloc");
    if (fn) {
        Interceptor.attach(fn, {
            onEnter(args) {
                send({type: "ext_hook", fn: "VirtualAlloc", size: args[1].toInt32()});
            }
        });
    }
}
'''

def register():
    return {"hook_valloc": cmd_hook_valloc}

def cmd_hook_valloc(dxg, *args):
    if not dxg.frida or not dxg.frida.session:
        return {"error": "Frida not attached"}
    try:
        s = dxg.frida.session.create_script(HOOK_CODE)
        s.on("message", lambda m, d: print(f"[EXT] {m}"))
        s.load()
        dxg.frida.scripts.append(s)
        return {"status": "OK"}
    except Exception as e:
        return {"error": str(e)}
