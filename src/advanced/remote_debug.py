"""
Remote Debug - Control DXG from another machine
"""
import socket
import threading
import json
import time


class RemoteDebugServer:
    """Simple TCP server for remote control"""

    def __init__(self, dxg_instance, host="0.0.0.0", port=9999):
        self.dxg = dxg_instance
        self.host = host
        self.port = port
        self.server = None
        self.running = False
        self.clients = []

    def start(self):
        """Start server"""
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.server.bind((self.host, self.port))
            self.server.listen(5)
            self.running = True
            threading.Thread(target=self._accept_loop, daemon=True).start()
            return {"status": "listening", "host": self.host, "port": self.port}
        except Exception as e:
            return {"error": str(e)}

    def _accept_loop(self):
        while self.running:
            try:
                self.server.settimeout(1.0)
                client, addr = self.server.accept()
                self.clients.append(client)
                threading.Thread(target=self._handle_client, args=(client, addr), daemon=True).start()
            except socket.timeout:
                continue
            except Exception:
                break

    def _handle_client(self, client, addr):
        try:
            buffer = ""
            while self.running:
                data = client.recv(4096)
                if not data:
                    break
                buffer += data.decode("utf-8", errors="ignore")
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    response = self._execute(line)
                    client.sendall((json.dumps(response) + "\n").encode("utf-8"))
        except Exception:
            pass
        finally:
            try:
                client.close()
            except Exception:
                pass
            if client in self.clients:
                self.clients.remove(client)

    def _execute(self, line):
        """Execute a command from client"""
        try:
            req = json.loads(line)
            cmd = req.get("cmd")
            args = req.get("args", [])

            method = getattr(self.dxg, f"cmd_{cmd}", None)
            if not method:
                return {"error": f"Unknown command: {cmd}"}

            result = method(*args)
            return {"result": str(result)}
        except Exception as e:
            return {"error": str(e)}

    def stop(self):
        self.running = False
        for c in self.clients[:]:
            try:
                c.close()
            except Exception:
                pass
        if self.server:
            try:
                self.server.close()
            except Exception:
                pass
        return {"status": "stopped"}


class RemoteDebugClient:
    """Client to control remote DXG"""

    def __init__(self, host="127.0.0.1", port=9999):
        self.host = host
        self.port = port

    def send(self, cmd, *args):
        """Send command"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            s.connect((self.host, self.port))
            req = json.dumps({"cmd": cmd, "args": list(args)}) + "\n"
            s.sendall(req.encode("utf-8"))
            response = s.recv(65536).decode("utf-8", errors="ignore")
            s.close()
            return json.loads(response)
        except Exception as e:
            return {"error": str(e)}
