// Botao Chat (F fisico, scancode) deve iniciar conversa com NPC. uso: fkey.mjs <pid>
import { spawnSync } from "node:child_process"; import path from "node:path"; import { connect } from "./lib.mjs";
const pid = process.argv[2]; const g = await connect();
console.log("load", await g.loadSave());
await g.call("warp_to_entrance", { entrance: 0xC1 }); await g.sleep(9000); await g.call("warp_to_entrance", { entrance: 0xC1 }); await g.sleep(9000);
await g.call("teleport_near_npc", { actorId: 0x3D, distance: 70 }); await g.sleep(1500);
const d0 = (await g.call("get_menu_state")).dialog; console.log("antes", JSON.stringify({ active: d0.active, textId: d0.textId }));
const k = spawnSync("powershell", ["-NoProfile", "-File", path.resolve(process.env.MCP_ROOT, "scripts/live/stage3/realkey.ps1"), "-TargetPid", pid, "-Vk", "0x46"], { encoding: "utf8" }); console.log("tecla F:", k.stdout.trim());
await g.sleep(2500); const d1 = (await g.call("get_menu_state")).dialog; console.log("depois", JSON.stringify({ active: d1.active, textId: d1.textId }));
console.log(d1.active && !d0.active ? "PASS: F iniciou a conversa" : "FAIL");
