// Teste 15: entradas repetidas (cliques/teclas em rajada alternando) — esperado: sem crash, estado final valido.
const base=process.env.MCP_ROOT.split("\\").join("/");
const {createApp}=await import(`file:///${base}/src/core/app.mjs`);const {loadProfile}=await import(`file:///${base}/src/core/profiles.mjs`);
const app=await createApp(loadProfile(process.env.PROFILE,process.env.PROFILES_DIR));
const call=async(n,a={})=>(await app.callTool(n,a)).structuredContent;const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const w=await call("inspect_ocarina_game");const W=w.width,H=w.height;
const vw=W/H>4/3?H*4/3:W,vh=W/H>4/3?H:W*3/4,ox=(W-vw)/2,oy=(H-vh)/2;
const px=(lx,ly)=>[Math.round(ox+(lx/320+.5)*vw),Math.round(oy+(.5-ly/240)*vh)];
const st=async()=>{const s=(await call("get_menu_state")); return {kind:s.kind,cfg:s.fileSelect?.configName,sel:s.fileSelect?.selectMode}};
const out={label:process.argv[2],window:`${W}x${H}`,before:await st(),runs:[]};
const spots={copy:px(-80,-20),erase:px(-80,-36.4),options:px(-80,-61.4),file1:px(-80,38.5)};
for(let r=0;r<4;r++){ const t0=Date.now();
  for(let i=0;i<10;i++){const [x,y]=Object.values(spots)[i%4];await call("click_ocarina_mouse",{x,y,button:i%3===0?"right":"left"});}
  for(let i=0;i<10;i++){await call("press_ocarina_key",{key:["ArrowDown","ArrowUp","Escape","Enter"][i%4]});}
  await sleep(2500); out.runs.push({run:r+1,ms:Date.now()-t0,state:await st()});}
// volta ao menu principal
for(let i=0;i<4;i++){await call("click_ocarina_mouse",{x:20,y:H-20,button:"right"});await sleep(700);}
out.after=await st(); console.log(JSON.stringify(out));
