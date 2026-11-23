import fs from "node:fs"; import { connect } from "./lib.mjs";
const g = await connect(); const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find(c => c.type === "image");
if (im) fs.writeFileSync(process.argv[2], Buffer.from(im.data, "base64")); const s = await g.call("get_menu_state"); console.log(JSON.stringify({dialog:s.dialog,pause:s.pause?.open,cs:s.cutsceneState}));
