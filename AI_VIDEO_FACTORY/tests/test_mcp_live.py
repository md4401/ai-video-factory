"""Teste REAL Claude<->Blender (camada do add-on blender-mcp): abre o Blender, liga o servidor local (localhost:9876),
consulta a cena, cria um objeto por codigo Python, consulta de novo e encerra o Blender."""
import json, socket, subprocess, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from production.scripts.lib import blender  # noqa: E402

boot = Path(tempfile.gettempdir()) / "mcp_boot.py"
boot.write_text("import bpy, blender_mcp_addon as m\n"
                "s = m.BlenderMCPServer(host='localhost', port=9876)\nbpy.types.blendermcp_server = s\ns.start()\n", encoding="utf-8")
proc = subprocess.Popen([blender(), "--python", str(boot)])


def cmd(tipo, params=None):
    with socket.create_connection(("localhost", 9876), timeout=30) as c:
        c.sendall(json.dumps({"type": tipo, "params": params or {}}).encode())
        buf = b""
        while True:
            buf += c.recv(65536)
            try: return json.loads(buf)
            except json.JSONDecodeError: continue


try:
    for _ in range(60):
        try: print("ping:", cmd("ping")); break
        except OSError: time.sleep(1)
    else: raise SystemExit("FALHA: servidor nao subiu")
    antes = cmd("get_scene_info")
    r = cmd("execute_code", {"code": "import bpy\nbpy.ops.mesh.primitive_cube_add(location=(0,0,1))\nbpy.context.object.name='CuboMCP'\nprint('criado')"})
    depois = cmd("get_scene_info")
    nomes = lambda x: [o["name"] for o in x["result"]["objects"]] if "result" in x else x
    print("antes:", nomes(antes)); print("exec:", r.get("status")); print("depois:", nomes(depois))
    assert "CuboMCP" in nomes(depois), "objeto criado via MCP nao apareceu"
    print("MCP_LIVE_OK")
finally:
    proc.terminate()
