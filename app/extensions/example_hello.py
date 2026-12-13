"""DXG Extension - Hello World"""

def register():
    return {"hello": cmd_hello}

def cmd_hello(dxg, *args):
    name = args[0] if args else "World"
    print(f"Hello, {name}!")
    return {"msg": f"Hello, {name}"}
