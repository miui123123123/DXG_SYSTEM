/*
 * Click Logger - Logs every key press with backtrace
 */
const user32 = Process.findModuleByName("user32.dll");
if (user32) {
    const getAsyncKeyState = user32.findExportByName("GetAsyncKeyState");
    if (getAsyncKeyState) {
        Interceptor.attach(getAsyncKeyState, {
            onEnter(args) {
                this.vKey = args[0].toInt32();
            },
            onLeave(retval) {
                const state = retval.toInt32();
                if (state & 0x8000) {
                    send({
                        type: "click",
                        vkey: this.vKey,
                        state: state,
                        backtrace: Thread.backtrace(this.context, Backtracer.ACCURATE)
                            .slice(0, 6)
                            .map(a => {
                                const s = DebugSymbol.fromAddress(a);
                                return s.name || a.toString();
                            }),
                        ts: Date.now()
                    });
                }
            }
        });
    }
}
