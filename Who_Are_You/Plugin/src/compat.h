#pragma once
// Stage 9 (0.37.0): recognizing DLC and other mods' content. See compat.cpp and
// Docs/Stage9_Compatibility_Spec.md.
#include <string_view>

namespace compat
{
	// At kDataLoaded: read SKSE\Plugins\WhoAreYou\Compat\*.json and give the mod's own "kind" keywords to the
	// races and magic effects of every loaded plugin that fit (the perks and scripts check those keywords).
	void Apply();

	// The keyword of a kind ("summon_undead" and so on), or nullptr before Apply or if the files don't name one.
	RE::BGSKeyword* KindKeyword(std::string_view a_kind);

	// WAY_Native functions (Papyrus).
	bool RegisterPapyrus(RE::BSScript::IVirtualMachine* a_vm);
}
