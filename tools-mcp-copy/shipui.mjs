// Testes 19/20: menu do Ship (ImGui) aberto nao pode vazar cliques ao jogo; apos fechar o jogo volta a responder.
const base=process.env.MCP_ROOT.split("\\").join("/");
const {createApp}=await import(`file:///${base}/src/core/app.mjs`);const {loadProfile}=await import(`file:///${base}/src/core/profiles.mjs`);
const app=await createApp(loadProfile(process.env.PROFILE,process.env.PROFILES_DIR));
const call=async(n,a={})=>(await app.callTool(n,a)).structuredContent;const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const kind=async()=>{const s=await call("get_menu_state");return `${s.kind}${s.fileSelect?`/${s.fileSelect.configName}`:""}`};
const w=await call("inspect_ocarina_game");const out={label:process.argv[2],window:`${w.width}x${w.height}`,steps:[]};
const log=async(n)=>out.steps.push({n,state:await kind()});
const click=async(x,y)=>{await call("click_ocarina_mouse",{x,y,button:"left"});await sleep(3000)};
await log("inicio");
// clica varias vezes nos itens da barra de menu (topo): abre/fecha menus do Ship
for(const x of [30,90,150,210]){await click(x,8);await log(`clique barra x=${x}`);}
// menu aberto: clique no meio do jogo
await click(30,8);await log("menu aberto (clique 30,8)");
await click(Math.round(w.width/2),Math.round(w.height/2));await log("clique no jogo com menu aberto");
// recuperacao: fecha menu e clica no titulo ate avancar
await call("press_ocarina_key",{key:"Escape"});await sleep(1500);await log("Escape");
for(let i=1;i<=3;i++){await click(Math.round(w.width/2),Math.round(w.height/2));await log(`recuperacao clique ${i}`);}
console.log(JSON.stringify(out,null,1));
