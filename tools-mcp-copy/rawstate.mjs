const root=process.env.MCP_ROOT;const {createApp}=await import(`file:///${root}/src/core/app.mjs`);const {loadProfile}=await import(`file:///${root}/src/core/profiles.mjs`);
const app=await createApp(loadProfile(process.env.PROFILE,process.env.PROFILES_DIR));const r=await app.callTool("get_menu_state",{});console.log(JSON.stringify(r.structuredContent.fileSelect));
