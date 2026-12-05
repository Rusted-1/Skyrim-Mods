// Who Are You? - SKSE plugin: the player's casting-speed bonus (Hagraven 5%, Inspired by a Wizard 2%).
// SPDX-License-Identifier: GPL-3.0-or-later
//
// How it works (Docs/Casting_Speed_Plugin_Plan.md, section 3a):
//   When a hand starts charging a spell, Skyrim calls ActorMagicCaster::SetCastingTimerForCharge
//   (vtable slot 0x14). It sets castingTimer, the seconds until the spell is ready, and the game
//   counts it down. We let Skyrim run first, then - only for the player's hands, and only for real
//   spells - divide that timer by (1 + bonus). Shouts, powers, scrolls and staffs are left alone.
//   The same hook is used by Constellations (Exit-9B) and Armillary (SeaSparrowOG).
//
//   The bonus comes from Papyrus: WAY_PlayerAlias calls WAY_Native.SetCastSpeed(percent) when the
//   story is written, on every save load and on "Reset my story". It's reset to 0 before any save
//   loads or a new game starts, so one save's bonus never leaks into another.

#include <atomic>

namespace
{
	constexpr float MAX_PERCENT = 90.0f;  // never let the charge time reach 0

	std::atomic<float> g_percent{ 0.0f };

	// ------------------------------------------------------------------ the hook
	struct SetCastingTimerForCharge
	{
		static void thunk(RE::ActorMagicCaster* a_caster)
		{
			func(a_caster);  // Skyrim sets castingTimer first

			const float percent = g_percent.load(std::memory_order_relaxed);
			if (percent <= 0.0f || !a_caster) {
				return;
			}
			const auto player = RE::PlayerCharacter::GetSingleton();
			if (!player || a_caster->actor != player) {
				return;
			}
			using Source = RE::MagicSystem::CastingSource;
			if (a_caster->castingSource != Source::kLeftHand && a_caster->castingSource != Source::kRightHand) {
				return;  // shouts and powers use the voice/instant casters
			}
			const auto spell = a_caster->currentSpell;
			if (!spell || spell->GetSpellType() != RE::MagicSystem::SpellType::kSpell) {
				return;  // scrolls and staffs have their own types
			}
			if (a_caster->castingTimer > 0.0f) {
				const float before = a_caster->castingTimer;
				a_caster->castingTimer = before / (1.0f + percent / 100.0f);
				// one line per cast, so the speed-up can be checked in the log instead of with a stopwatch
				SKSE::log::info("{} ({} hand): charge {:.3f} s -> {:.3f} s",
					spell->GetName(), a_caster->castingSource == Source::kLeftHand ? "left" : "right",
					before, a_caster->castingTimer);
			}
		}

		static inline REL::Relocation<decltype(thunk)> func;
		static constexpr std::size_t idx = 0x14;
	};

	void InstallHook()
	{
		REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_ActorMagicCaster[0] };
		SetCastingTimerForCharge::func = vtbl.write_vfunc(SetCastingTimerForCharge::idx, SetCastingTimerForCharge::thunk);
		SKSE::log::info("Hooked ActorMagicCaster::SetCastingTimerForCharge (vtable {:X}, slot 0x14)", vtbl.address());
	}

	// ------------------------------------------------------------------ Papyrus: WAY_Native
	void SetCastSpeed(RE::StaticFunctionTag*, float a_percent)
	{
		const float clamped = std::clamp(a_percent, 0.0f, MAX_PERCENT);
		g_percent.store(clamped, std::memory_order_relaxed);
		SKSE::log::info("Casting speed bonus set to {}%", clamped);
	}

	float GetCastSpeed(RE::StaticFunctionTag*)
	{
		return g_percent.load(std::memory_order_relaxed);
	}

	bool RegisterPapyrus(RE::BSScript::IVirtualMachine* a_vm)
	{
		a_vm->RegisterFunction("SetCastSpeed"sv, "WAY_Native"sv, SetCastSpeed);
		a_vm->RegisterFunction("GetCastSpeed"sv, "WAY_Native"sv, GetCastSpeed);
		return true;
	}

	// ------------------------------------------------------------------ save loads / new game
	void OnMessage(SKSE::MessagingInterface::Message* a_msg)
	{
		switch (a_msg->type) {
		case SKSE::MessagingInterface::kPreLoadGame:
		case SKSE::MessagingInterface::kNewGame:
			g_percent.store(0.0f, std::memory_order_relaxed);  // the save's own script sends its number
			break;
		default:
			break;
		}
	}
}

SKSEPluginLoad(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("Who Are You? plugin {} loading, game {}", "0.5.0", REL::Module::get().version().string());

	InstallHook();
	if (!SKSE::GetPapyrusInterface()->Register(RegisterPapyrus)) {
		SKSE::log::error("Could not register WAY_Native functions");
	}
	if (!SKSE::GetMessagingInterface()->RegisterListener(OnMessage)) {
		SKSE::log::error("Could not listen for save loads");
	}
	SKSE::log::info("Loaded");
	return true;
}
