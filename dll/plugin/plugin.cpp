// Vanilla Mouse/Keyboard for the official Ship of Harkinian, as a mod loader plugin.
// soh.exe on disk is never changed: the new code is mapped into memory and the changed functions jump to it.
#include <windows.h>

#include <cstdint>
#include <string>
#include <vector>

#include "soh_plugin_api.h"
#include "runtime.h"

namespace {

unsigned char* gImage = nullptr;

using ControlDeckCtor = void* (*)(void*, std::vector<uint32_t>*);

// Runs inside OTRGlobals' constructor, on the game's thread, after its runtime is ready.
void* ControlDeckHook(void* self, std::vector<uint32_t>* buttons) {
    using Function = void (*)();
    for (size_t i = 0; i < kInitializersCount; ++i) {
        reinterpret_cast<Function>(gImage + kInitializers[i])();
    }
    reinterpret_cast<Function>(gImage + kRegisterNew)();
    buttons->push_back(0x01000000); // BTN_CUSTOM_DIALOGUE: talk/interact, F by default
    return reinterpret_cast<ControlDeckCtor>(runtime::Host() + kControlDeckCtor)(self, buttons);
}

// Keeps the settings as they were before the mod's first run, so it can be undone.
void BackUpSettings(const std::wstring& game) {
    const std::wstring settings = game + L"\\shipofharkinian.json";
    CopyFileW(settings.c_str(), (settings + L".antes-do-vmk").c_str(), TRUE);
}

void AnnounceMod() {
    wchar_t existing[1024] = {};
    GetEnvironmentVariableW(L"SOH_MODLOADER_MODS", existing, 1024);
    std::wstring names = existing;
    names += names.empty() ? L"Vanilla Mouse/Keyboard" : L";Vanilla Mouse/Keyboard";
    SetEnvironmentVariableW(L"SOH_MODLOADER_MODS", names.c_str());
    _wputenv_s(L"SOH_MODLOADER_MODS", names.c_str());
}

void Fail(const SohPluginContext* context, const wchar_t* message) {
    context->log(message);
    MessageBoxW(nullptr, message, L"Vanilla Mouse/Keyboard", MB_ICONWARNING | MB_OK);
}

} // namespace

extern "C" __declspec(dllexport) bool SohPluginInitialize(const SohPluginContext* context) {
    if (context == nullptr || context->api_version != SOH_PLUGIN_API_VERSION) {
        return false;
    }
    if (!runtime::HostIsSupported()) {
        Fail(context, L"Este mod funciona somente com o soh.exe oficial 9.3.2. O jogo vai abrir sem ele.");
        return false;
    }
    if (*reinterpret_cast<void**>(runtime::Host() + kOtrInstance) != nullptr) {
        Fail(context, L"O mod carregou tarde demais. Atualize o version.dll do SoH Mod Loader.");
        return false;
    }
    gImage = runtime::MapImage();
    if (gImage == nullptr) {
        context->log(L"Vanilla Mouse/Keyboard: no memory near soh.exe");
        return false;
    }
    BackUpSettings(context->game_directory);
    AnnounceMod();
    runtime::SetHook(gImage, kHookSlot, reinterpret_cast<void*>(&ControlDeckHook));
    if (!runtime::Install(gImage)) {
        context->log(L"Vanilla Mouse/Keyboard: could not install the redirects");
        return false;
    }
    context->log(L"Vanilla Mouse/Keyboard loaded");
    return true;
}
