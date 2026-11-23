// Teste 17/18: mod habilitado/desabilitado. uso: modtoggle.mjs <label>. Clica no titulo 3x e depois usa teclado/controle.
const base=process.env.MCP_ROOT.split("\\").join("/");
const {createApp}=await import(`file:///${base}/src/core/app.mjs`);const {loadProfile}=await import(`file:///${base}/src/core/profiles.mjs`);
const app=await createApp(loadProfile(process.env.PROFILE,process.env.PROFILES_DIR));
const call=async(n,a={})=>(await app.callTool(n,a)).structuredContent;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const kind=async()=>{const s=await call("get_menu_state");return `${s.kind}${s.fileSelect?`/${s.fileSelect.configName}`:""}`};
const w=await call("inspect_ocarina_game"); const out={label:process.argv[2],window:`${w.width}x${w.height}`,steps:[]};
const log=async(n)=>{out.steps.push({n,state:await kind()});};
await log("inicio");
for(let i=1;i<=3;i++){await call("click_ocarina_mouse",{x:Math.round(w.width/2),y:Math.round(w.height/2),button:"left"});await sleep(3500);await log(`clique mouse ${i}`);}
for(const b of ["START","A"]){await call("press_game_button",{button:b});await sleep(3500);await log(`botao ${b}`);}
console.log(JSON.stringify(out,null,1));
