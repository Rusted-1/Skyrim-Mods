// Who Are You? - SKSE plugin: the player's casting-speed bonus (Hagraven 5%, Inspired by a Wizard 2%),
// the soul-trap block of the fear Kidnapped by necromancers (0.7.1), and the bandit-camp chest cut of
// the fear The bandit raid (0.7.2), and parts of the Conquered perks (0.8.0): more gold and gems in
// bandit-camp chests, faster undead summoning, and telling Papyrus which actors are the player's summons.
// Good moments (0.10.0): casting speed per magic school (The ice cream prank) and double harvests
// (The ingredient hunter).
// Good chains build 3 (0.16.0): attack speed (swinging, bow drawing; undead attacking slower) through the
// animation's weapon-speed channels, and casting speed per spell keyword (fire, frost, shock, summons).
// Injuries (0.9.2): slower spell charging (Magic makes you sick), telling Papyrus what was made at a forge
// or an alchemy lab (Melted the forge, Alchemy disaster), and harvests that give nothing (Alchemy disaster).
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

#include "compat.h"

#include <array>
#include <intrin.h>  // _ReturnAddress (0.24.17)
#include <atomic>
#include <cmath>
#include <cstring>
#include <format>
#include <mutex>
#include <random>
#include <shared_mutex>
#include <unordered_map>
#include <unordered_set>

namespace
{
	constexpr float MAX_PERCENT = 90.0f;  // never let the charge time reach 0

	std::atomic<float> g_percent{ 0.0f };
	std::atomic<bool>  g_blockSoulTrap{ false };
	// The undead conquered (0.8.0): spells with this keyword on one of their effects (undead summoning)
	// charge this much faster on top of g_percent. 100 = twice as fast.
	std::atomic<float>           g_summonPercent{ 0.0f };
	std::atomic<RE::BGSKeyword*> g_summonKeyword{ nullptr };
	// Magic makes you sick (0.9.2): the charge time is multiplied by this (2 = twice as long).
	std::atomic<float> g_castSlow{ 1.0f };
	// Good moments (Stage 4): per-school bonus, % faster (Alteration, Conjuration, Destruction,
	// Illusion, Restoration: the order of their actor values, kAlteration..kRestoration).
	std::array<std::atomic<float>, 5> g_schoolPercent{};
	float SchoolPercent(RE::MagicItem* a_spell)
	{
		const auto skill = static_cast<int>(a_spell->GetAssociatedSkill()) - static_cast<int>(RE::ActorValue::kAlteration);
		return skill >= 0 && skill < 5 ? g_schoolPercent[skill].load(std::memory_order_relaxed) : 0.0f;
	}
	bool AnySchoolPercent()
	{
		for (const auto& p : g_schoolPercent) {
			if (p.load(std::memory_order_relaxed) > 0.0f) {
				return true;
			}
		}
		return false;
	}
	// Melted the forge / Alchemy disaster (0.9.2): which crafting WAY_PlayerAlias wants to hear about,
	// and the % chance that a harvested plant gives nothing.
	std::atomic<bool>  g_watchForge{ false };
	std::atomic<bool> g_research{ false };  // 0.24.0: the step 5 research log (Testing page)
	std::atomic<int>  g_overMode{ 0 };      // 0.24.18: Pockets and pouches, see "Stage 4 step 5e" below
	std::atomic<int>  g_weightRules{ 0 };   // 0.24.18
	void              PackChanged();        // 0.24.18
	std::atomic<bool>  g_watchAlchemy{ false };
	std::atomic<float> g_harvestLoss{ 0.0f };
	std::atomic<float> g_harvestDouble{ 0.0f };  // The ingredient hunter: % chance a plant gives double
	// The ingredient hunter's second perk and Mastery (0.15.0): % chances a plant gives 3x, 4x, 5x
	std::array<std::atomic<float>, 3> g_harvestMore{};

	bool HasEffectKeyword(RE::MagicItem* a_spell, RE::BGSKeyword* a_keyword)
	{
		if (!a_spell || !a_keyword) {
			return false;
		}
		for (const auto effect : a_spell->effects) {
			if (effect && effect->baseEffect && effect->baseEffect->HasKeyword(a_keyword)) {
				return true;
			}
		}
		return false;
	}

	// Good chains build 3 (0.16.0): casting speed by the spell's keyword (MagicDamageFire and so on):
	// g_castKwPct always, g_dualKwPct only while both hands hold a spell with that keyword and the
	// player isn't dual-casting (Fire and flame Mastery). g_weaponHandCast: a one-handed weapon in the
	// other hand (Watching the fighters).
	constexpr std::size_t CAST_KEYWORDS = 8;
	std::array<std::atomic<RE::BGSKeyword*>, CAST_KEYWORDS> g_castKw{};
	std::array<std::atomic<float>, CAST_KEYWORDS>          g_castKwPct{};
	std::array<std::atomic<float>, CAST_KEYWORDS>          g_dualKwPct{};
	std::atomic<float>                                     g_weaponHandCast{ 0.0f };
	bool AnyKeywordCast()
	{
		for (std::size_t i = 0; i < CAST_KEYWORDS; ++i) {
			if (g_castKwPct[i].load(std::memory_order_relaxed) != 0.0f || g_dualKwPct[i].load(std::memory_order_relaxed) != 0.0f) {
				return true;
			}
		}
		return g_weaponHandCast.load(std::memory_order_relaxed) != 0.0f;
	}
	bool IsOneHandedWeapon(RE::TESForm* a_form)
	{
		const auto w = a_form ? a_form->As<RE::TESObjectWEAP>() : nullptr;
		return w && (w->IsOneHandedSword() || w->IsOneHandedDagger() || w->IsOneHandedAxe() || w->IsOneHandedMace());
	}
	float KeywordCastSpeed(RE::ActorMagicCaster* a_caster, RE::Actor* a_actor, RE::MagicItem* a_spell, bool a_left)
	{
		float speed = 1.0f;
		const auto inLeft = a_actor->GetEquippedObject(true);
		const auto inRight = a_actor->GetEquippedObject(false);
		for (std::size_t i = 0; i < CAST_KEYWORDS; ++i) {
			const auto kw = g_castKw[i].load(std::memory_order_relaxed);
			if (!kw || !HasEffectKeyword(a_spell, kw)) {
				continue;
			}
			speed *= 1.0f + g_castKwPct[i].load(std::memory_order_relaxed) / 100.0f;
			const float dual = g_dualKwPct[i].load(std::memory_order_relaxed);
			if (dual != 0.0f && !a_caster->GetIsDualCasting()) {
				const auto l = inLeft ? inLeft->As<RE::SpellItem>() : nullptr;
				const auto r = inRight ? inRight->As<RE::SpellItem>() : nullptr;
				if (l && r && HasEffectKeyword(l, kw) && HasEffectKeyword(r, kw)) {
					speed *= 1.0f + dual / 100.0f;
				}
			}
		}
		const float weaponHand = g_weaponHandCast.load(std::memory_order_relaxed);
		if (weaponHand != 0.0f && IsOneHandedWeapon(a_left ? inRight : inLeft)) {
			speed *= 1.0f + weaponHand / 100.0f;
		}
		return (std::max)(speed, 0.1f);
	}

	// Stage 9 (0.37.0): the summoning-speed bonus names vanilla's MagicSummonUndead; a summoning or raising spell
	// from a mod without it counts too when the compatibility pass recognized it (WAY_SummonUndead).
	bool SummonKindTwin(RE::MagicItem* a_spell, RE::BGSKeyword* a_keyword)
	{
		constexpr RE::FormID MAGIC_SUMMON_UNDEAD = 0x0002482B;
		return a_keyword && a_keyword->GetFormID() == MAGIC_SUMMON_UNDEAD && HasEffectKeyword(a_spell, compat::KindKeyword("summon_undead"));
	}

	// ------------------------------------------------------------------ the hook
	struct SetCastingTimerForCharge
	{
		static void thunk(RE::ActorMagicCaster* a_caster)
		{
			func(a_caster);  // Skyrim sets castingTimer first

			const float general = g_percent.load(std::memory_order_relaxed);
			const float summon = g_summonPercent.load(std::memory_order_relaxed);
			const float slow = g_castSlow.load(std::memory_order_relaxed);
			if ((general <= 0.0f && summon <= 0.0f && slow == 1.0f && !AnySchoolPercent() && !AnyKeywordCast()) || !a_caster) {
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
			float speed = 1.0f + general / 100.0f;
			if (summon > 0.0f && (HasEffectKeyword(spell, g_summonKeyword.load(std::memory_order_relaxed)) ||
									 SummonKindTwin(spell, g_summonKeyword.load(std::memory_order_relaxed)))) {
				speed *= 1.0f + summon / 100.0f;
			}
			speed *= 1.0f + SchoolPercent(spell) / 100.0f;  // e.g. The ice cream prank: Illusion
			speed *= KeywordCastSpeed(a_caster, player, spell, a_caster->castingSource == Source::kLeftHand);  // 0.16.0
			speed /= slow;  // Magic makes you sick: 2 = half as fast, so twice as long
			if (a_caster->castingTimer > 0.0f && speed != 1.0f) {
				const float before = a_caster->castingTimer;
				a_caster->castingTimer = before / speed;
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

	// ------------------------------------------------------------------ attack speed (0.16.0)
	// Docs/Stage4_Good_Chains_Spec.md, build 3. Every actor has two animation "weapon speed channels"
	// (ActorWeaponSpeedChannel, ActorLeftWeaponSpeedChannel). Each frame the channel's update works out
	// the hand's attack speed the game's way (the WeaponSpeedMult actor value - Quick Shot, Ordinator,
	// Blade and Blunt and so on - times the weapon's own speed; or a mod's replacement of that, like
	// Comprehensive Attack Rate Patch) and hands it to the animation as weaponSpeedMult /
	// leftWeaponSpeedMult. We let it run first and then multiply its value by our own factor, so our %
	// always goes on top of whatever the game and other mods worked out. Only the animation speed
	// changes: the actor value, the stats menu and other mods' conditions see the same numbers as before.
	// Which actor a channel belongs to is learned when the actor makes its channels
	// (IAnimationGraphManagerHolder::CreateAnimationChannels), so nothing is guessed about their layout.
	enum AttackKind : std::size_t
	{
		kAttackAll,        // every weapon and fists (Stiff Fingers takes 15% off)
		kAttackMelee,      // a sword .. warhammer in this hand (Quick Hands)
		kAttackBow,        // a bow (Arrow through the window)
		kAttackUnarmed,    // this hand empty (Throwing hands)
		kAttackSpellHand,  // a one-handed weapon here, a spell in the other hand (Watching the fighters)
		kAttackVsUndead,   // a hostile undead within 5 m (Rage against the dead)
		kAttackVsVampire,  // a hostile vampire within 5 m (A vampire friend)
		kAttackKinds
	};
	constexpr std::array<std::string_view, kAttackKinds> ATTACK_KIND_NAMES{ "all", "melee", "bow", "unarmed",
		"spell_hand", "vs_undead", "vs_vampire" };
	std::array<std::atomic<float>, kAttackKinds> g_attack{};
	std::atomic<bool>                            g_attackOn{ true };  // the Testing page's switch
	std::atomic<bool>                            g_undeadNear{ false };
	std::atomic<bool>                            g_vampireNear{ false };
	// Rage against the dead B / Mastery: hostile undead this close to the player attack this much slower
	std::array<std::atomic<float>, 2> g_slowMeters{};
	std::array<std::atomic<float>, 2> g_slowPct{};
	std::atomic<RE::BGSKeyword*>      g_undeadKeyword{ nullptr };
	// Summon the Swarm (0.22.0): everyone on the player's side within g_hasteMeters of the Swarm's commander
	// attacks g_hastePct faster (his aura; its movement speed is a cloak in the plugin)
	std::shared_mutex     g_hasteLock;
	RE::ActorHandle       g_hasteCenter;
	std::atomic<float>    g_hasteMeters{ 0.0f };
	std::atomic<float>    g_hastePct{ 0.0f };

	struct ChannelOwner
	{
		RE::ActorHandle actor;
		bool            left;
	};
	std::shared_mutex                                                       g_channelLock;
	std::unordered_map<const RE::BSAnimationGraphChannel*, ChannelOwner>   g_channels;
	std::uintptr_t                                                          g_rightChannelVtbl = 0;
	std::uintptr_t                                                          g_leftChannelVtbl = 0;
	std::atomic<bool>                                                       g_channelsSeen{ false };
	std::array<std::atomic<float>, 2>                                       g_lastPlayerFactor{};  // for the log

	bool AnyAttackBonus()
	{
		for (const auto& a : g_attack) {
			if (a.load(std::memory_order_relaxed) != 0.0f) {
				return true;
			}
		}
		return g_slowPct[0].load(std::memory_order_relaxed) > 0.0f || g_slowPct[1].load(std::memory_order_relaxed) > 0.0f ||
		       g_hastePct.load(std::memory_order_relaxed) > 0.0f;
	}

	float PlayerAttackFactor(RE::Actor* a_player, bool a_left)
	{
		float pct = g_attack[kAttackAll].load(std::memory_order_relaxed);
		const auto here = a_player->GetEquippedObject(a_left);
		const auto there = a_player->GetEquippedObject(!a_left);
		const auto weap = here ? here->As<RE::TESObjectWEAP>() : nullptr;
		if (!here || (weap && weap->IsHandToHandMelee())) {
			pct += g_attack[kAttackUnarmed].load(std::memory_order_relaxed);
		} else if (weap && weap->IsBow()) {
			pct += g_attack[kAttackBow].load(std::memory_order_relaxed);
		} else if (weap && weap->IsMelee()) {
			pct += g_attack[kAttackMelee].load(std::memory_order_relaxed);
			if (IsOneHandedWeapon(weap) && there && there->As<RE::SpellItem>()) {
				pct += g_attack[kAttackSpellHand].load(std::memory_order_relaxed);
			}
		}
		if (g_undeadNear.load(std::memory_order_relaxed)) {
			pct += g_attack[kAttackVsUndead].load(std::memory_order_relaxed);
		}
		if (g_vampireNear.load(std::memory_order_relaxed)) {
			pct += g_attack[kAttackVsVampire].load(std::memory_order_relaxed);
		}
		return (std::max)(1.0f + pct / 100.0f, 0.1f);
	}

	float OtherAttackFactor(RE::Actor* a_actor, RE::Actor* a_player)
	{
		const float pct0 = g_slowPct[0].load(std::memory_order_relaxed);
		const float pct1 = g_slowPct[1].load(std::memory_order_relaxed);
		const auto  kw = g_undeadKeyword.load(std::memory_order_relaxed);
		if ((pct0 <= 0.0f && pct1 <= 0.0f) || !kw || a_actor->IsDead()) {
			return 1.0f;
		}
		const auto race = a_actor->GetRace();
		if (!(race && race->HasKeyword(kw)) && !a_actor->HasKeyword(kw)) {
			return 1.0f;
		}
		const float d = a_actor->GetPosition().GetDistance(a_player->GetPosition());
		float pct = 0.0f;
		if (pct0 > 0.0f && d <= g_slowMeters[0].load(std::memory_order_relaxed) * 70.0f) {  // 70 units = 1 m
			pct = pct0;
		}
		if (pct1 > pct && d <= g_slowMeters[1].load(std::memory_order_relaxed) * 70.0f) {
			pct = pct1;
		}
		if (pct <= 0.0f || !a_actor->IsHostileToActor(a_player)) {
			return 1.0f;
		}
		return (std::max)(1.0f - pct / 100.0f, 0.1f);
	}

	// The Swarm commander's aura (0.22.0): the player, or anyone alive not hostile to the player, within
	// g_hasteMeters of the living commander, in the same cell or worldspace.
	float HasteFactor(RE::Actor* a_actor, RE::Actor* a_player)
	{
		const float pct = g_hastePct.load(std::memory_order_relaxed);
		if (pct <= 0.0f) {
			return 1.0f;
		}
		RE::ActorHandle center;
		{
			std::shared_lock lock(g_hasteLock);
			center = g_hasteCenter;
		}
		const auto c = center.get();
		if (!c || c->IsDead() || a_actor->IsDead()) {
			return 1.0f;
		}
		const auto world = c->GetWorldspace();
		if (world ? world != a_actor->GetWorldspace() : c->GetParentCell() != a_actor->GetParentCell()) {
			return 1.0f;
		}
		if (a_actor->GetPosition().GetDistance(c->GetPosition()) > g_hasteMeters.load(std::memory_order_relaxed) * 70.0f) {
			return 1.0f;
		}
		if (a_actor != a_player && a_actor->IsHostileToActor(a_player)) {
			return 1.0f;
		}
		return 1.0f + pct / 100.0f;
	}

	float AttackFactor(RE::Actor* a_actor, bool a_left)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player || !a_actor) {
			return 1.0f;
		}
		const float own = a_actor == player ? PlayerAttackFactor(player, a_left) : OtherAttackFactor(a_actor, player);
		return own * HasteFactor(a_actor, player);
	}

	template <bool LEFT>
	struct PollWeaponSpeed
	{
		static void thunk(RE::BSAnimationGraphChannel* a_this, bool a_arg)
		{
			func(a_this, a_arg);  // the game (and any other mod) works out the speed first
			if (!a_this || !g_attackOn.load(std::memory_order_relaxed) || !AnyAttackBonus()) {
				return;
			}
			RE::ActorHandle owner;
			{
				std::shared_lock lock(g_channelLock);
				const auto it = g_channels.find(a_this);
				if (it == g_channels.end()) {
					return;
				}
				owner = it->second.actor;
			}
			const auto actor = owner.get();
			if (!actor) {
				return;
			}
			const float factor = AttackFactor(actor.get(), LEFT);
			float value = 0.0f;
			std::memcpy(&value, &a_this->value, sizeof(value));
			if (actor.get() == RE::PlayerCharacter::GetSingleton()) {
				const float last = g_lastPlayerFactor[LEFT].exchange(factor);
				if (last != factor) {  // one line whenever the player's factor changes, for testing
					SKSE::log::info("Attack speed ({} hand): x{:.2f} (the game's value {:.3f})", LEFT ? "left" : "right", factor, value);
				}
			}
			if (factor == 1.0f || !(value > 0.01f && value < 20.0f)) {
				return;  // nothing to do, or not a speed we recognise: leave it as the game made it
			}
			value *= factor;
			std::memcpy(&a_this->value, &value, sizeof(value));
		}

		static inline REL::Relocation<decltype(thunk)> func;
		static constexpr std::size_t idx = 0x01;  // BSAnimationGraphChannel::PollChannelUpdateImpl
	};

	template <class T>
	struct CreateAnimationChannels
	{
		static bool thunk(RE::IAnimationGraphManagerHolder* a_this,
			RE::BSScrapArray<RE::BSTSmartPointer<RE::BSAnimationGraphChannel>>& a_channels)
		{
			const bool result = func(a_this, a_channels);
			const auto ref = static_cast<RE::TESObjectREFR*>(a_this);
			const auto actor = ref ? ref->As<RE::Actor>() : nullptr;
			if (!actor) {
				return result;
			}
			std::unique_lock lock(g_channelLock);
			for (const auto& channel : a_channels) {
				const auto ch = channel.get();
				if (!ch) {
					continue;
				}
				const auto vtbl = *reinterpret_cast<const std::uintptr_t*>(ch);
				if (vtbl == g_rightChannelVtbl || vtbl == g_leftChannelVtbl) {
					g_channels[ch] = { actor->GetHandle(), vtbl == g_leftChannelVtbl };
					if (actor == RE::PlayerCharacter::GetSingleton() && !g_channelsSeen.exchange(true)) {
						SKSE::log::info("Attack speed: found the player's weapon-speed channels");
					}
				}
			}
			return result;
		}

		static inline REL::Relocation<decltype(thunk)> func;
		static constexpr std::size_t idx = 0x0A;
	};

	void InstallAttackSpeedHook()
	{
		REL::Relocation<std::uintptr_t> right{ RE::VTABLE_BSTAnimationGraphDataChannel_Actor_float_ActorWeaponSpeedChannel_[0] };
		REL::Relocation<std::uintptr_t> left{ RE::VTABLE_BSTAnimationGraphDataChannel_Actor_float_ActorLeftWeaponSpeedChannel_[0] };
		g_rightChannelVtbl = right.address();
		g_leftChannelVtbl = left.address();
		PollWeaponSpeed<false>::func = right.write_vfunc(PollWeaponSpeed<false>::idx, PollWeaponSpeed<false>::thunk);
		PollWeaponSpeed<true>::func = left.write_vfunc(PollWeaponSpeed<true>::idx, PollWeaponSpeed<true>::thunk);
		// IAnimationGraphManagerHolder is the 4th vtable of Character and PlayerCharacter (after TESForm,
		// BSHandleRefObject and BSTEventSink<BSAnimationGraphEvent>; the base order of TESObjectREFR)
		REL::Relocation<std::uintptr_t> npc{ RE::VTABLE_Character[3] };
		REL::Relocation<std::uintptr_t> pc{ RE::VTABLE_PlayerCharacter[3] };
		CreateAnimationChannels<RE::Character>::func = npc.write_vfunc(0x0A, CreateAnimationChannels<RE::Character>::thunk);
		CreateAnimationChannels<RE::PlayerCharacter>::func = pc.write_vfunc(0x0A, CreateAnimationChannels<RE::PlayerCharacter>::thunk);
		SKSE::log::info("Hooked the weapon-speed channels ({:X}, {:X}) and CreateAnimationChannels", g_rightChannelVtbl, g_leftChannelVtbl);
	}

	// ------------------------------------------------------------------ the soul-trap block (0.7.1)
	// Docs/Soul_Trap_Block_Plan.md. Every soul trap goes through Papyrus Actor.TrapSoul (vanilla's
	// magicSoulTrapFXScript, GIST for Azura's Star and the Black Star, other mods). Its native wrapper
	// sets up the two arguments and then jumps (E9 rel32, at +0x6, SE and AE) to the game's own
	// Actor::TrapSoul(caster, victim), which returns true when a soul went into a gem. We redirect that
	// jump: while the fear is on and the player is the caster we return false (no soul trapped);
	// otherwise we call whatever the jump pointed to, so the game - or a mod that replaced
	// Actor::TrapSoul, like YASTM - runs exactly as before. Address Library IDs from YASTM (MIT).
	constexpr REL::RelocationID PAPYRUS_TRAPSOUL{ 53948, 54772 };  // papyrus::Actor::TrapSoul
	constexpr REL::RelocationID ACTOR_TRAPSOUL{ 37863, 38818 };    // Actor::TrapSoul
	constexpr std::ptrdiff_t    JUMP_OFFSET = 0x6;

	struct TrapSoul
	{
		static bool thunk(RE::Actor* a_caster, RE::Actor* a_victim)
		{
			if (g_blockSoulTrap.load(std::memory_order_relaxed) && a_caster &&
				a_caster == RE::PlayerCharacter::GetSingleton()) {
				SKSE::log::info("Soul trap blocked (fear of the undead): {}",
					a_victim ? a_victim->GetName() : "?");
				SKSE::ModCallbackEvent e{ "WAY_SoulTrapBlocked", "", 0.0f, nullptr };
				SKSE::GetModCallbackEventSource()->SendEvent(&e);  // WAY_PlayerAlias shows the message
				return false;
			}
			return func(a_caster, a_victim);
		}

		static inline REL::Relocation<decltype(thunk)> func;
	};

	bool g_soulHookInstalled = false;

	// ------------------------------------------------------------------ the bandit-camp chest cut (0.7.2)
	// The bandit raid: you take only part of the loot in bandit camps. Cutting it as you pick it up
	// meant watching it vanish, so it's cut BEFORE you see it: when the player opens (activates) a
	// container in a bandit camp for the first time, part of its gold, gems, potions, ingredients,
	// arrows and soul gems is removed. The activate event comes in while the game is still handling
	// the activation; the container menu opens afterwards. Containers already cut are kept in the
	// plugin's own save data, so a chest is never cut twice. (Bandit bodies are cut by Papyrus, at death.)
	std::atomic<float>         g_lootCut{ 0.0f };  // percent taken; 0 = fear off
	std::atomic<float>         g_lootBonus{ 0.0f };  // bandits conquered (0.8.0): percent more gold and gems; 0 = off
	RE::BGSKeyword*            g_campKeyword = nullptr;
	RE::BGSKeyword*            g_gemKeyword = nullptr;
	std::mutex                 g_cutLock;
	std::unordered_set<RE::FormID> g_cutContainers;

	bool IsLootKind(RE::TESBoundObject& a_obj)
	{
		switch (a_obj.GetFormType()) {
		case RE::FormType::AlchemyItem:  // potions and food
		case RE::FormType::Ingredient:
		case RE::FormType::Ammo:
		case RE::FormType::SoulGem:
			return true;
		case RE::FormType::Misc:  // gold and gems (keys are KeyMaster, never cut)
			{
				if (a_obj.GetFormID() == 0xF) {
					return true;  // Gold001
				}
				const auto kw = a_obj.As<RE::BGSKeywordForm>();
				return g_gemKeyword && kw && kw->HasKeyword(g_gemKeyword);
			}
		default:
			return false;
		}
	}

	void CutContainer(RE::TESObjectREFR* a_ref, float a_percent)
	{
		static std::mt19937 rng{ std::random_device{}() };
		std::uniform_real_distribution<float> roll(0.0f, 1.0f);
		auto inv = a_ref->GetInventory([](RE::TESBoundObject& o) { return IsLootKind(o); });  // fills leveled lists
		int taken = 0;
		for (auto& [obj, data] : inv) {
			const auto count = data.first;
			if (count <= 0 || (data.second && data.second->IsQuestObject())) {
				continue;
			}
			const float cut = count * a_percent / 100.0f;
			auto n = static_cast<std::int32_t>(cut);
			if (roll(rng) < cut - static_cast<float>(n)) {
				++n;  // e.g. 1 potion at 50%: a coin flip
			}
			if (n > 0) {
				a_ref->RemoveItem(obj, n, RE::ITEM_REMOVE_REASON::kRemove, nullptr, nullptr);
				taken += n;
			}
		}
		SKSE::log::info("Bandit camp container {} ({:08X}): took {} item(s)", a_ref->GetName(), a_ref->GetFormID(), taken);
	}

	// Bandits conquered (0.8.0): "find more valuables in their chests". Gold and gems only.
	void BoostContainer(RE::TESObjectREFR* a_ref, float a_percent)
	{
		static std::mt19937 rng{ std::random_device{}() };
		std::uniform_real_distribution<float> roll(0.0f, 1.0f);
		auto inv = a_ref->GetInventory([](RE::TESBoundObject& o) {
			if (o.GetFormType() != RE::FormType::Misc) {
				return false;
			}
			const auto kw = o.As<RE::BGSKeywordForm>();
			return o.GetFormID() == 0xF || (g_gemKeyword && kw && kw->HasKeyword(g_gemKeyword));
		});
		int added = 0;
		for (auto& [obj, data] : inv) {
			const auto count = data.first;
			if (count <= 0 || (data.second && data.second->IsQuestObject())) {
				continue;
			}
			const float more = count * a_percent / 100.0f;
			auto n = static_cast<std::int32_t>(more);
			if (roll(rng) < more - static_cast<float>(n)) {
				++n;  // e.g. 1 gem at 50%: a coin flip for a second one
			}
			if (n > 0) {
				a_ref->AddObjectToContainer(obj, nullptr, n, nullptr);
				added += n;
			}
		}
		SKSE::log::info("Bandit camp container {} ({:08X}): added {} gold/gem item(s)", a_ref->GetName(), a_ref->GetFormID(), added);
	}

	class ActivateSink final : public RE::BSTEventSink<RE::TESActivateEvent>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::TESActivateEvent* a_event, RE::BSTEventSource<RE::TESActivateEvent>*) override
		{
			const float percent = g_lootCut.load(std::memory_order_relaxed);
			const float bonus = g_lootBonus.load(std::memory_order_relaxed);
			const auto  player = RE::PlayerCharacter::GetSingleton();
			if ((percent <= 0.0f && bonus <= 0.0f) || !a_event || !player || a_event->actionRef.get() != player || !a_event->objectActivated) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const auto ref = a_event->objectActivated.get();
			const auto base = ref->GetBaseObject();
			if (!base || base->GetFormType() != RE::FormType::Container) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const auto loc = player->GetCurrentLocation();
			if (!loc || !g_campKeyword || !loc->HasKeyword(g_campKeyword)) {
				return RE::BSEventNotifyControl::kContinue;
			}
			{
				std::scoped_lock lock(g_cutLock);
				if (!g_cutContainers.insert(ref->GetFormID()).second) {
					return RE::BSEventNotifyControl::kContinue;  // cut (or boosted) before
				}
			}
			if (percent > 0.0f) {
				CutContainer(ref, percent);
			} else {
				BoostContainer(ref, bonus);
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	ActivateSink g_activateSink;

	// ------------------------------------------------------------------ injuries (0.9.2)
	// Skyrim.esm keywords of forges (the Skyforge has its own) - not tanning racks, smelters,
	// grindstones or workbenches (Rusted-1: "Only at the forge").
	constexpr RE::FormID FORGE_KEYWORDS[] = { 0x00088105, 0x000F46CE };  // CraftingSmithingForge, CraftingSmithingSkyforge
	constexpr RE::FormID GREEN_THUMB = 0x00105F2E;                       // perk: two ingredients per plant

	bool AtForge(RE::PlayerCharacter* a_player)
	{
		const auto furniture = a_player->GetOccupiedFurniture().get();
		const auto base = furniture ? furniture->GetBaseObject() : nullptr;
		const auto keywords = base ? base->As<RE::BGSKeywordForm>() : nullptr;
		if (!keywords) {
			return false;
		}
		for (const auto id : FORGE_KEYWORDS) {
			const auto kw = RE::TESForm::LookupByID<RE::BGSKeyword>(id);
			if (kw && keywords->HasKeyword(kw)) {
				return true;
			}
		}
		return false;
	}

	// ------------------------------------------------------------------ Stage 4 step 5c (0.24.13): alchemy
	// The freezing Argonian: potions and poisons the player made last longer (in AdjustActiveEffect below).
	// The ingredient hunter: at an alchemy lab, each ingredient a brew uses has a chance to come back. The
	// ingredient counts are noted when the crafting menu opens and after each brew; a frame after a brew is
	// reported the counts are compared, and each ingredient that went down rolls once per piece used. (This
	// doesn't depend on the game reporting ingredients leaving the pack, which the research never showed.)
	std::atomic<float> g_potionLonger{ 0.0f };    // % longer for potions the player made
	std::atomic<float> g_poisonLonger{ 0.0f };    // % longer for poisons the player made
	// 0.29.0 (Stage 5d): Conquered spiders. Frostbite Venom the player puts on a target is this many times as strong.
	std::atomic<float> g_venomBoost{ 1.0f };
	std::atomic<RE::FormID> g_venomId{ 0 };
	std::atomic<float> g_ingredientKeep{ 0.0f };  // % chance an ingredient a brew uses comes back
	std::mutex                                   g_ingrLock;
	std::unordered_map<RE::FormID, std::int32_t> g_ingrBefore;  // ingredient counts before the next brew
	bool                                         g_ingrNoted = false;

	bool AtAlchemyLab(RE::PlayerCharacter* a_player)
	{
		const auto furniture = a_player->GetOccupiedFurniture().get();
		const auto base = furniture ? furniture->GetBaseObject() : nullptr;
		const auto lab = base ? base->As<RE::TESFurniture>() : nullptr;
		if (!lab) {
			return false;
		}
		using Bench = RE::TESFurniture::WorkBenchData::BenchType;
		const auto type = lab->workBenchData.benchType.get();
		return type == Bench::kAlchemy || type == Bench::kAlchemyExperiment;
	}

	std::unordered_map<RE::FormID, std::int32_t> IngredientCounts(RE::PlayerCharacter* a_player)
	{
		std::unordered_map<RE::FormID, std::int32_t> out;
		for (const auto& [obj, n] : a_player->GetInventoryCounts([](RE::TESBoundObject& o) { return o.Is(RE::FormType::Ingredient); })) {
			if (obj && n > 0) {
				out[obj->GetFormID()] = n;
			}
		}
		return out;
	}

	void NoteIngredients()
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player) {
			return;
		}
		auto now = IngredientCounts(player);
		std::unique_lock lock(g_ingrLock);
		g_ingrBefore = std::move(now);
		g_ingrNoted = true;
	}

	void KeepIngredients(int a_try)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		const float keep = g_ingredientKeep.load(std::memory_order_relaxed);
		if (!player || keep <= 0.0f) {
			return;
		}
		auto now = IngredientCounts(player);
		std::vector<std::pair<RE::FormID, std::int32_t>> used;
		{
			std::unique_lock lock(g_ingrLock);
			if (!g_ingrNoted) {
				g_ingrBefore = now;
				g_ingrNoted = true;
				SKSE::log::info("Ingredients kept: no counts from before this brew (noted now for the next one)");
				return;
			}
			for (const auto& [id, had] : g_ingrBefore) {
				const auto it = now.find(id);
				const std::int32_t has = it == now.end() ? 0 : it->second;
				if (has < had) {
					used.emplace_back(id, had - has);
				}
			}
		}
		if (used.empty()) {
			if (a_try < 3) {  // the game may take the ingredients a frame after it reports the potion
				SKSE::GetTaskInterface()->AddTask([a_try]() { KeepIngredients(a_try + 1); });
			} else {
				SKSE::log::info("Ingredients kept: no ingredient went down after the brew");
				std::unique_lock lock(g_ingrLock);
				g_ingrBefore = std::move(now);
			}
			return;
		}
		static std::mt19937 rng{ std::random_device{}() };
		std::uniform_real_distribution<float> roll(0.0f, 100.0f);
		std::string names;
		int kept = 0;
		int usedAll = 0;
		for (const auto& [id, n] : used) {
			const auto item = RE::TESForm::LookupByID<RE::TESBoundObject>(id);
			if (!item) {
				continue;
			}
			int back = 0;
			for (int k = 0; k < n; ++k) {
				if (roll(rng) < keep) {
					++back;
				}
			}
			usedAll += n;
			if (back > 0) {
				player->AddObjectToContainer(item, nullptr, back, nullptr);
				now[id] += back;
				kept += back;
				names += (names.empty() ? "" : ", ") + std::string(item->GetName()) + (back > 1 ? std::format(" x{}", back) : "");
			}
		}
		{
			std::unique_lock lock(g_ingrLock);
			g_ingrBefore = std::move(now);
		}
		SKSE::log::info("Ingredients kept: {} of {} used came back ({:.0f}% each){}{}", kept, usedAll, keep,
			names.empty() ? "" : ": ", names);
		if (kept > 0) {
			SKSE::ModCallbackEvent e{ "WAY_IngredientKept", RE::BSFixedString(names.c_str()), static_cast<float>(kept), nullptr };
			SKSE::GetModCallbackEventSource()->SendEvent(&e);  // WAY_PlayerAlias shows a notification
		}
	}

	// ------------------------------------------------------------------ Stage 4 step 5b (0.25.0): Born to smith
	// Materials: smithing recipes (a forge, the Skyforge, an armor workbench or a grindstone, by their keywords,
	// so mods' benches with the same keywords count) need 1/g_smithDivisor of their materials, rounded up. Only the
	// player uses recipes. The original counts are kept, so a lower divisor (or 1) puts them back.
	// Refunds: like the ingredient hunter, the counts of materials (misc items and ingredients) are noted when the
	// crafting menu opens and after each craft; after a craft the counts are compared. Improving (a grindstone or
	// workbench) gives all its materials back with g_smithImproveRefund% (one roll); making at a forge gives each
	// kind back with g_smithMakeRefund%. Made gear: WAY_PlayerAlias makes it Epic or Legendary ("WAY_SmithMade").
	constexpr RE::FormID SMITH_BENCH_KEYWORDS[] = { 0x00088105, 0x000F46CE, 0x00088108, 0x000ADB78 };  // forge, Skyforge, grindstone, armor table
	std::atomic<int>   g_smithDivisor{ 1 };
	std::atomic<float> g_smithImproveRefund{ 0.0f };
	std::atomic<float> g_smithMakeRefund{ 0.0f };
	std::atomic<int>   g_smithMadeLevel{ 0 };  // 1 Epic, 2 Legendary
	std::unordered_map<RE::BGSConstructibleObject*, std::vector<std::int32_t>> g_recipeOriginal;  // main thread only
	int g_recipeDivisorNow = 1;
	std::mutex                                   g_smithLock;
	std::unordered_map<RE::FormID, std::int32_t> g_smithBefore;
	bool                                         g_smithNoted = false;

	bool IsSmithingRecipe(const RE::BGSConstructibleObject* a_recipe)
	{
		if (!a_recipe || !a_recipe->benchKeyword) {
			return false;
		}
		const auto id = a_recipe->benchKeyword->GetFormID();
		return std::ranges::find(SMITH_BENCH_KEYWORDS, id) != std::end(SMITH_BENCH_KEYWORDS);
	}

	void ApplyRecipeMaterials(int a_divisor)  // main thread
	{
		const auto data = RE::TESDataHandler::GetSingleton();
		if (!data || (a_divisor == g_recipeDivisorNow && (a_divisor == 1 || !g_recipeOriginal.empty()))) {
			return;
		}
		int recipes = 0;
		for (const auto recipe : data->GetFormArray<RE::BGSConstructibleObject>()) {
			if (!IsSmithingRecipe(recipe) || !recipe->requiredItems.containerObjects) {
				continue;
			}
			auto it = g_recipeOriginal.find(recipe);
			if (it == g_recipeOriginal.end()) {
				if (a_divisor == 1) {
					continue;  // never changed
				}
				std::vector<std::int32_t> counts;
				for (std::uint32_t i = 0; i < recipe->requiredItems.numContainerObjects; ++i) {
					const auto entry = recipe->requiredItems.containerObjects[i];
					counts.push_back(entry ? entry->count : 0);
				}
				it = g_recipeOriginal.emplace(recipe, std::move(counts)).first;
			}
			const auto& original = it->second;
			for (std::uint32_t i = 0; i < recipe->requiredItems.numContainerObjects && i < original.size(); ++i) {
				const auto entry = recipe->requiredItems.containerObjects[i];
				if (entry && original[i] > 0) {
					entry->count = a_divisor <= 1 ? original[i] : (std::max)(1, (original[i] + a_divisor - 1) / a_divisor);
				}
			}
			++recipes;
		}
		g_recipeDivisorNow = a_divisor;
		SKSE::log::info("Born to smith: {} smithing recipes now need {} of their materials", recipes,
			a_divisor <= 1 ? "all" : a_divisor == 2 ? "half" : "a quarter");
	}

	std::unordered_map<RE::FormID, std::int32_t> MaterialCounts(RE::PlayerCharacter* a_player)
	{
		std::unordered_map<RE::FormID, std::int32_t> out;
		for (const auto& [obj, n] : a_player->GetInventoryCounts([](RE::TESBoundObject& o) {
				 return o.Is(RE::FormType::Misc) || o.Is(RE::FormType::Ingredient);
			 })) {
			if (obj && n > 0) {
				out[obj->GetFormID()] = n;
			}
		}
		return out;
	}

	bool SmithRefundsOn()
	{
		return g_smithImproveRefund.load(std::memory_order_relaxed) > 0.0f || g_smithMakeRefund.load(std::memory_order_relaxed) > 0.0f;
	}

	void NoteMaterials()
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player) {
			return;
		}
		auto now = MaterialCounts(player);
		std::unique_lock lock(g_smithLock);
		g_smithBefore = std::move(now);
		g_smithNoted = true;
	}

	// a_improve: at a grindstone or workbench (all back, one roll); else at a forge (each kind, one roll each)
	void RefundMaterials(bool a_improve, int a_try)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		const float chance = (a_improve ? g_smithImproveRefund : g_smithMakeRefund).load(std::memory_order_relaxed);
		if (!player) {
			return;
		}
		auto now = MaterialCounts(player);
		std::vector<std::pair<RE::FormID, std::int32_t>> used;
		{
			std::unique_lock lock(g_smithLock);
			if (!g_smithNoted) {
				g_smithBefore = std::move(now);
				g_smithNoted = true;
				SKSE::log::info("Born to smith: no counts from before this craft (noted now for the next one)");
				return;
			}
			for (const auto& [id, had] : g_smithBefore) {
				const auto it = now.find(id);
				const std::int32_t has = it == now.end() ? 0 : it->second;
				if (has < had) {
					used.emplace_back(id, had - has);
				}
			}
		}
		if (used.empty()) {
			if (a_try < 3) {  // the game may take the materials a frame after it reports the craft
				SKSE::GetTaskInterface()->AddTask([a_improve, a_try]() { RefundMaterials(a_improve, a_try + 1); });
			} else {
				SKSE::log::info("Born to smith: no material went down after the craft");
				std::unique_lock lock(g_smithLock);
				g_smithBefore = std::move(now);
			}
			return;
		}
		static std::mt19937 rng{ std::random_device{}() };
		std::uniform_real_distribution<float> roll(0.0f, 100.0f);
		const bool allBack = a_improve && chance > 0.0f && roll(rng) < chance;
		std::string names;
		int back = 0;
		int usedAll = 0;
		for (const auto& [id, n] : used) {
			const auto item = RE::TESForm::LookupByID<RE::TESBoundObject>(id);
			if (!item) {
				continue;
			}
			usedAll += n;
			if (allBack || (!a_improve && chance > 0.0f && roll(rng) < chance)) {
				player->AddObjectToContainer(item, nullptr, n, nullptr);
				now[id] += n;
				back += n;
				names += (names.empty() ? "" : ", ") + std::string(item->GetName()) + (n > 1 ? std::format(" x{}", n) : "");
			}
		}
		{
			std::unique_lock lock(g_smithLock);
			g_smithBefore = std::move(now);
		}
		SKSE::log::info("Born to smith: {} - {} of {} materials came back ({:.0f}% {}){}{}", a_improve ? "improving" : "making",
			back, usedAll, chance, a_improve ? "for all of them" : "for each kind", names.empty() ? "" : ": ", names);
		if (back > 0) {
			SKSE::ModCallbackEvent e{ "WAY_SmithRefund", RE::BSFixedString(names.c_str()), static_cast<float>(back), nullptr };
			SKSE::GetModCallbackEventSource()->SendEvent(&e);  // WAY_PlayerAlias shows a notification
		}
	}

	// A grindstone or an armor workbench (improving)
	bool AtImproveBench(RE::PlayerCharacter* a_player)
	{
		const auto furniture = a_player->GetOccupiedFurniture().get();
		const auto base = furniture ? furniture->GetBaseObject() : nullptr;
		const auto bench = base ? base->As<RE::TESFurniture>() : nullptr;
		if (!bench) {
			return false;
		}
		using Bench = RE::TESFurniture::WorkBenchData::BenchType;
		const auto type = bench->workBenchData.benchType.get();
		return type == Bench::kSmithingWeapon || type == Bench::kSmithingArmor;
	}

	void SetSmithing(RE::StaticFunctionTag*, std::int32_t a_divisor, float a_improveRefund, float a_makeRefund, std::int32_t a_madeLevel)
	{
		const int divisor = a_divisor >= 4 ? 4 : a_divisor >= 2 ? 2 : 1;
		g_smithDivisor.store(divisor, std::memory_order_relaxed);
		g_smithImproveRefund.store(std::clamp(a_improveRefund, 0.0f, 100.0f), std::memory_order_relaxed);
		g_smithMakeRefund.store(std::clamp(a_makeRefund, 0.0f, 100.0f), std::memory_order_relaxed);
		g_smithMadeLevel.store(std::clamp(a_madeLevel, 0, 2), std::memory_order_relaxed);
		SKSE::log::info("Born to smith: materials 1/{}, improving refund {}%, making refund {}% a kind, made gear {}", divisor,
			a_improveRefund, a_makeRefund, a_madeLevel == 2 ? "Legendary" : a_madeLevel == 1 ? "Epic" : "as usual");
		SKSE::GetTaskInterface()->AddTask([divisor]() { ApplyRecipeMaterials(divisor); });
	}

	// Notes the ingredient counts as the crafting menu opens (at an alchemy lab, when the ingredient hunter is on)
	// and, 0.25.0, the material counts (Born to smith's refunds)
	class CraftingMenuSink final : public RE::BSTEventSink<RE::MenuOpenCloseEvent>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::MenuOpenCloseEvent* a_event, RE::BSTEventSource<RE::MenuOpenCloseEvent>*) override
		{
			if (a_event && a_event->opening && a_event->menuName == RE::CraftingMenu::MENU_NAME &&
				g_ingredientKeep.load(std::memory_order_relaxed) > 0.0f) {
				SKSE::GetTaskInterface()->AddTask([]() { NoteIngredients(); });
			}
			if (a_event && a_event->opening && a_event->menuName == RE::CraftingMenu::MENU_NAME && SmithRefundsOn()) {
				SKSE::GetTaskInterface()->AddTask([]() { NoteMaterials(); });  // 0.25.0
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	CraftingMenuSink g_craftingMenuSink;

	void SetAlchemyBonuses(RE::StaticFunctionTag*, float a_potionPct, float a_poisonPct, float a_keepPct)
	{
		g_potionLonger.store(std::clamp(a_potionPct, 0.0f, 500.0f), std::memory_order_relaxed);
		g_poisonLonger.store(std::clamp(a_poisonPct, 0.0f, 500.0f), std::memory_order_relaxed);
		g_ingredientKeep.store(std::clamp(a_keepPct, 0.0f, 100.0f), std::memory_order_relaxed);
		SKSE::log::info("Alchemy: potions you make last {}% longer, poisons {}% longer; ingredients kept {}%", a_potionPct,
			a_poisonPct, a_keepPct);
	}

	// 0.29.0 (Stage 5d): Conquered spiders: a_venom (vanilla Frostbite Venom) the player poisons with is a_mult
	// times as strong (1 = off). WAY_PlayerAlias.SendFearsToPlugin sends it on every load and change.
	void SetVenomBoost(RE::StaticFunctionTag*, float a_mult, RE::AlchemyItem* a_venom)
	{
		g_venomBoost.store(std::clamp(a_mult, 1.0f, 10.0f), std::memory_order_relaxed);
		g_venomId.store(a_venom ? a_venom->GetFormID() : 0, std::memory_order_relaxed);
		SKSE::log::info("Venom: {} on your weapon is {}x as strong", a_venom ? a_venom->GetName() : "none", a_mult);
	}

	// Something was crafted: things made at a forge, and potions and poisons (not food: the cooking pot
	// makes AlchemyItems too) go to WAY_PlayerAlias as the "WAY_Crafted" mod event.
	class CraftSink final : public RE::BSTEventSink<RE::ItemCrafted::Event>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::ItemCrafted::Event* a_event, RE::BSTEventSource<RE::ItemCrafted::Event>*) override
		{
			const bool forge = g_watchForge.load(std::memory_order_relaxed);
			const bool alchemy = g_watchAlchemy.load(std::memory_order_relaxed);
			const auto player = RE::PlayerCharacter::GetSingleton();
			if (g_research.load(std::memory_order_relaxed) && a_event && a_event->item && player) {  // 0.24.0
				const auto furniture = player->GetOccupiedFurniture().get();
				const auto station = furniture ? furniture->GetBaseObject() : nullptr;
				SKSE::log::info("Research: crafted {} ({:08X}, {}), flags {} {} {}, at {} ({:08X})", a_event->item->GetName(),
					a_event->item->GetFormID(), RE::FormTypeToString(a_event->item->GetFormType()), a_event->unk08,
					a_event->unk09, a_event->unk0A, station ? station->GetName() : "?", station ? station->GetFormID() : 0);
			}
			if (a_event && a_event->item && player && g_ingredientKeep.load(std::memory_order_relaxed) > 0.0f) {  // 0.24.13
				const auto brewed = a_event->item->As<RE::AlchemyItem>();
				if (brewed && !brewed->IsFood() && AtAlchemyLab(player)) {
					SKSE::GetTaskInterface()->AddTask([]() { KeepIngredients(0); });
				}
			}
			if (a_event && a_event->item && player && !a_event->item->As<RE::AlchemyItem>()) {  // 0.25.0: Born to smith
				const bool atForge = AtForge(player);
				const bool improving = !atForge && AtImproveBench(player);
				if ((improving && g_smithImproveRefund.load(std::memory_order_relaxed) > 0.0f) ||
					(atForge && g_smithMakeRefund.load(std::memory_order_relaxed) > 0.0f)) {
					SKSE::GetTaskInterface()->AddTask([improving]() { RefundMaterials(improving, 0); });
				}
				const int level = g_smithMadeLevel.load(std::memory_order_relaxed);
				const auto weapon = a_event->item->As<RE::TESObjectWEAP>();
				const auto armor = a_event->item->As<RE::TESObjectARMO>();
				if (atForge && level > 0 && ((weapon && !weapon->IsStaff()) || (armor && armor->GetArmorRating() > 0))) {
					SKSE::log::info("Born to smith: {} ({:08X}) made at a forge, to be {}", a_event->item->GetName(),
						a_event->item->GetFormID(), level == 2 ? "Legendary" : "Epic");
					SKSE::ModCallbackEvent e{ "WAY_SmithMade", "", static_cast<float>(level), a_event->item };
					SKSE::GetModCallbackEventSource()->SendEvent(&e);  // WAY_PlayerAlias improves it
				}
			}
			if ((!forge && !alchemy) || !a_event || !a_event->item || !player) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const char* what = nullptr;
			if (const auto potion = a_event->item->As<RE::AlchemyItem>()) {
				if (alchemy && !potion->IsFood()) {
					what = "alchemy";
				}
			} else if (forge && AtForge(player)) {
				what = "forge";
			}
			if (what) {
				SKSE::log::info("Crafted {} ({:08X}): {}", a_event->item->GetName(), a_event->item->GetFormID(), what);
				SKSE::ModCallbackEvent e{ "WAY_Crafted", what, 0.0f, a_event->item };
				SKSE::GetModCallbackEventSource()->SendEvent(&e);
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	CraftSink g_craftSink;

	// The player harvested a plant: a g_harvestLoss% chance it gave nothing. The item is taken back on
	// the next frame (after the game has added it): one, or two with the Green Thumb perk.
	// Otherwise a g_harvestDouble% chance it gives double: the same number again.
	class HarvestSink final : public RE::BSTEventSink<RE::TESHarvestedEvent::ItemHarvested>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::TESHarvestedEvent::ItemHarvested* a_event,
			RE::BSTEventSource<RE::TESHarvestedEvent::ItemHarvested>*) override
		{
			const float loss = g_harvestLoss.load(std::memory_order_relaxed);
			const float twice = g_harvestDouble.load(std::memory_order_relaxed);
			const float more3 = g_harvestMore[0].load(std::memory_order_relaxed);
			const float more4 = g_harvestMore[1].load(std::memory_order_relaxed);
			const float more5 = g_harvestMore[2].load(std::memory_order_relaxed);
			const bool  more = more3 > 0.0f || more4 > 0.0f || more5 > 0.0f;
			const auto  player = RE::PlayerCharacter::GetSingleton();
			if ((loss <= 0.0f && twice <= 0.0f && !more) || !a_event || !a_event->produceItem || !player ||
				a_event->harvester != player) {
				return RE::BSEventNotifyControl::kContinue;
			}
			static std::mt19937 rng{ std::random_device{}() };
			std::uniform_real_distribution<float> roll(0.0f, 100.0f);
			const auto item = a_event->produceItem;
			if (loss <= 0.0f || roll(rng) >= loss) {
				std::int32_t times = twice > 0.0f && roll(rng) < twice ? 2 : 1;
				if (more) {  // one roll: 5x below more5, 4x below more5 + more4, 3x below all three
					const float r = roll(rng);
					const std::int32_t up = r < more5 ? 5 : r < more5 + more4 ? 4 : r < more5 + more4 + more3 ? 3 : 1;
					times = (std::max)(times, up);
				}
				if (times > 1) {
					SKSE::GetTaskInterface()->AddTask([item, times]() {
						const auto pc = RE::PlayerCharacter::GetSingleton();
						if (!pc) {
							return;
						}
						const auto perk = RE::TESForm::LookupByID<RE::BGSPerk>(GREEN_THUMB);
						const std::int32_t n = (perk && pc->HasPerk(perk) ? 2 : 1) * (times - 1);
						pc->AddObjectToContainer(item, nullptr, n, nullptr);
						SKSE::log::info("Harvest x{}: {} ({:08X}), +{}", times, item->GetName(), item->GetFormID(), n);
					});
				}
				return RE::BSEventNotifyControl::kContinue;
			}
			SKSE::GetTaskInterface()->AddTask([item]() {
				const auto pc = RE::PlayerCharacter::GetSingleton();
				if (!pc) {
					return;
				}
				const auto perk = RE::TESForm::LookupByID<RE::BGSPerk>(GREEN_THUMB);
				std::int32_t n = perk && pc->HasPerk(perk) ? 2 : 1;
				const auto counts = pc->GetInventoryCounts();
				const auto have = counts.find(item);
				n = have == counts.end() ? 0 : (std::min)(n, have->second);
				if (n > 0) {
					pc->RemoveItem(item, n, RE::ITEM_REMOVE_REASON::kRemove, nullptr, nullptr);
					SKSE::ModCallbackEvent e{ "WAY_HarvestLost", "", static_cast<float>(n), item };
					SKSE::GetModCallbackEventSource()->SendEvent(&e);  // WAY_PlayerAlias shows the message
				}
				SKSE::log::info("Harvest lost: {} ({:08X}), took back {}", item->GetName(), item->GetFormID(), n);
			});
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	HarvestSink g_harvestSink;

	// save data: the containers already cut ('CUTS', version 1: count, then form IDs)
	constexpr std::uint32_t SAVE_ID = 'WAYU';
	constexpr std::uint32_t CUTS = 'CUTS';

	void OnSave(SKSE::SerializationInterface* a_intfc)
	{
		std::scoped_lock lock(g_cutLock);
		if (!a_intfc->OpenRecord(CUTS, 1)) {
			SKSE::log::error("Could not save the cut containers");
			return;
		}
		const auto count = static_cast<std::uint32_t>(g_cutContainers.size());
		a_intfc->WriteRecordData(count);
		for (const auto id : g_cutContainers) {
			a_intfc->WriteRecordData(id);
		}
	}

	void OnLoad(SKSE::SerializationInterface* a_intfc)
	{
		std::scoped_lock lock(g_cutLock);
		g_cutContainers.clear();
		std::uint32_t type, version, length;
		while (a_intfc->GetNextRecordInfo(type, version, length)) {
			if (type != CUTS || version != 1) {
				continue;
			}
			std::uint32_t count = 0;
			a_intfc->ReadRecordData(count);
			for (std::uint32_t i = 0; i < count; ++i) {
				RE::FormID id = 0, now = 0;
				a_intfc->ReadRecordData(id);
				if (a_intfc->ResolveFormID(id, now)) {  // load order may have changed
					g_cutContainers.insert(now);
				}
			}
		}
		SKSE::log::info("{} bandit-camp container(s) already cut in this save", g_cutContainers.size());
	}

	void OnRevert(SKSE::SerializationInterface*)
	{
		std::scoped_lock lock(g_cutLock);
		g_cutContainers.clear();
	}

	void InstallSoulTrapHook()
	{
		const auto site = PAPYRUS_TRAPSOUL.address() + JUMP_OFFSET;
		const auto expected = ACTOR_TRAPSOUL.address();
		if (!site || !expected || *reinterpret_cast<const std::uint8_t*>(site) != 0xE9) {
			SKSE::log::error("Soul-trap block NOT installed: Actor.TrapSoul doesn't look as expected "
							 "(another mod changed it, or an unknown game version). Soul gems can still be filled.");
			return;
		}
		const auto target = site + 5 + *reinterpret_cast<const std::int32_t*>(site + 1);
		TrapSoul::func = SKSE::GetTrampoline().write_branch<5>(site, TrapSoul::thunk);
		g_soulHookInstalled = true;
		SKSE::log::info("Hooked the jump to Actor::TrapSoul ({:X}){}", target,
			target == expected ? "" : " - it already pointed somewhere else (another mod); calling that");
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

	void SetSoulTrapBlocked(RE::StaticFunctionTag*, bool a_blocked)
	{
		g_blockSoulTrap.store(a_blocked, std::memory_order_relaxed);
		SKSE::log::info("Soul-trap block {}", a_blocked ? "on" : "off");
	}

	bool SoulTrapBlockWorks(RE::StaticFunctionTag*)
	{
		return g_soulHookInstalled;
	}

	void SetBanditLootCut(RE::StaticFunctionTag*, float a_percent, RE::BGSKeyword* a_camp, RE::BGSKeyword* a_gem)
	{
		g_campKeyword = a_camp;
		g_gemKeyword = a_gem;
		g_lootCut.store(std::clamp(a_percent, 0.0f, 100.0f), std::memory_order_relaxed);
		SKSE::log::info("Bandit-camp loot cut {}%", a_percent);
	}

	void SetBanditLootBonus(RE::StaticFunctionTag*, float a_percent)
	{
		g_lootBonus.store(std::clamp(a_percent, 0.0f, 500.0f), std::memory_order_relaxed);
		SKSE::log::info("Bandit-camp loot bonus {}%", a_percent);
	}

	void SetSummonCastSpeed(RE::StaticFunctionTag*, float a_percent, RE::BGSKeyword* a_keyword)
	{
		g_summonKeyword.store(a_keyword, std::memory_order_relaxed);
		g_summonPercent.store(std::clamp(a_percent, 0.0f, 400.0f), std::memory_order_relaxed);
		SKSE::log::info("Summoning speed bonus {}% (keyword {})", a_percent, a_keyword ? a_keyword->GetFormEditorID() : "none");
	}

	bool IsPlayerSummon(RE::StaticFunctionTag*, RE::Actor* a_actor)
	{
		if (!a_actor || !a_actor->IsCommandedActor()) {
			return false;
		}
		const auto commander = a_actor->GetCommandingActor();
		return commander && commander.get() == RE::PlayerCharacter::GetSingleton();
	}

	// Good chains (0.11.3): every actor the player commands right now - summons and raised dead alike,
	// from any mod that uses Skyrim's summoning (the player's process keeps the list). Read only.
	std::vector<RE::Actor*> GetPlayerSummons(RE::StaticFunctionTag*)
	{
		std::vector<RE::Actor*> out;
		const auto player = RE::PlayerCharacter::GetSingleton();
		const auto process = player ? player->GetActorRuntimeData().currentProcess : nullptr;
		if (!process || !process->middleHigh) {
			return out;
		}
		for (const auto& data : process->middleHigh->commandedActors) {
			if (const auto actor = data.commandedActor.get(); actor) {
				out.push_back(actor.get());
			}
		}
		return out;
	}

	// Good chains (0.13.0): living actors hostile to the player within a_radius game units of a_center
	// (explosions, burns that jump, knockdowns around you). Loaded actors only. Read only.
	std::vector<RE::Actor*> GetHostilesNear(RE::StaticFunctionTag*, RE::TESObjectREFR* a_center, float a_radius)
	{
		std::vector<RE::Actor*> out;
		const auto player = RE::PlayerCharacter::GetSingleton();
		const auto lists = RE::ProcessLists::GetSingleton();
		if (!player || !lists || !a_center) {
			return out;
		}
		const auto center = a_center->GetPosition();
		for (const auto& handle : lists->highActorHandles) {
			const auto actor = handle.get();
			if (actor && actor.get() != player && !actor->IsDead() &&
				actor->GetPosition().GetDistance(center) <= a_radius && actor->IsHostileToActor(player)) {
				out.push_back(actor.get());
			}
		}
		return out;
	}

	// ------------------------------------------------------------------ Breach of Oblivion (0.23.0)
	// Build 4f. The beam's enemy: the living actor hostile to the player nearest a_center, within a_radius game
	// units. Loaded actors only. Read only (as GetHostilesNear). None if none.
	RE::Actor* NearestHostile(RE::StaticFunctionTag*, RE::TESObjectREFR* a_center, float a_radius)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		const auto lists = RE::ProcessLists::GetSingleton();
		if (!player || !lists || !a_center) {
			return nullptr;
		}
		const auto center = a_center->GetPosition();
		RE::Actor* best = nullptr;
		float bestDist = a_radius;
		for (const auto& handle : lists->highActorHandles) {
			const auto actor = handle.get();
			if (!actor || actor.get() == player || actor->IsDead() || !actor->IsHostileToActor(player)) {
				continue;
			}
			const float dist = actor->GetPosition().GetDistance(center);
			if (dist <= bestDist) {
				bestDist = dist;
				best = actor.get();
			}
		}
		return best;
	}

	// The gate stands in the open with nothing to bump into (Rusted-1, 2026-12-07: no collision; his own model
	// edit would have meant shipping a changed Creation Club mesh, so it's done here instead). Marks the
	// reference as having no collision (for when its 3D loads again) and moves its loaded model's collision to
	// the non-colliding layer, on the main thread. Not a hook: two calls into the game's own functions.
	void SetNoCollision(RE::StaticFunctionTag*, RE::TESObjectREFR* a_ref)
	{
		if (!a_ref) {
			return;
		}
		const auto handle = a_ref->CreateRefHandle();
		SKSE::GetTaskInterface()->AddTask([handle]() {
			const auto ref = handle.get();
			if (!ref) {
				return;
			}
			ref->SetCollision(false);
			if (const auto root = ref->Get3D()) {
				root->SetCollisionLayer(RE::COL_LAYER::kNonCollidable);
			}
			SKSE::log::info("[script] Breach of Oblivion: the gate has no collision ({:08X}, 3D {})", ref->GetFormID(),
				ref->Get3D() ? "loaded" : "not loaded");
		});
	}

	// ------------------------------------------------------------------ the armies (0.22.1)
	// Docs/Undead_Powers_Design.md. Each Papyrus call on an actor waits for a frame, so WAY_Army's ticks took
	// seconds with 31 soldiers (Rusted-1's first Swarm test: waves 5-7 s apart, late and scattered attacks).
	// These do the per-soldier and per-enemy work in one call each. Read only.

	// a and b in the same worldspace (outdoors) or the same cell (indoors)
	bool SameSpace(RE::TESObjectREFR* a_a, RE::TESObjectREFR* a_b)
	{
		const auto world = a_a->GetWorldspace();
		return world ? world == a_b->GetWorldspace() : a_a->GetParentCell() == a_b->GetParentCell();
	}

	bool IsBossLike(RE::Actor* a_actor, RE::BGSLocationRefType* a_boss, RE::TESRace* a_priest, RE::BGSKeyword* a_dragon)
	{
		// as WAY_PlayerAlias.IsBoss (boss ref type, unique, dragon priest), and dragons
		const auto refType = a_actor->extraList.GetByType<RE::ExtraLocationRefType>();
		if (a_boss && refType && refType->locRefType == a_boss) {
			return true;
		}
		const auto base = a_actor->GetActorBase();
		if (base && base->IsUnique()) {
			return true;
		}
		const auto race = a_actor->GetRace();
		return (a_priest && race == a_priest) || (a_dragon && (a_actor->HasKeyword(a_dragon) || (race && race->HasKeyword(a_dragon))));
	}

	struct Foe
	{
		RE::Actor* actor;
		float      health;
		float      dist;   // from the player
		bool       boss;
		int        load;   // squads on it
	};

	// living actors hostile to the player within a_radius game units of the player, where the player is
	std::vector<Foe> FoesNear(RE::Actor* a_player, float a_radius, RE::BGSLocationRefType* a_boss, RE::TESRace* a_priest, RE::BGSKeyword* a_dragon)
	{
		std::vector<Foe> out;
		const auto lists = RE::ProcessLists::GetSingleton();
		if (!lists) {
			return out;
		}
		const auto here = a_player->GetPosition();
		for (const auto& handle : lists->highActorHandles) {
			const auto actor = handle.get();
			if (!actor || actor.get() == a_player || actor->IsDead() || actor->IsDisabled() || !SameSpace(actor.get(), a_player)) {
				continue;
			}
			const float d = actor->GetPosition().GetDistance(here);
			if (d <= a_radius && actor->IsHostileToActor(a_player)) {
				out.push_back({ actor.get(), actor->AsActorValueOwner()->GetActorValue(RE::ActorValue::kHealth), d,
					IsBossLike(actor.get(), a_boss, a_priest, a_dragon), 0 });
			}
		}
		return out;
	}

	bool LiveFoe(RE::Actor* a_actor, RE::Actor* a_player, float a_reach)
	{
		return a_actor && !a_actor->IsDead() && !a_actor->IsDisabled() && SameSpace(a_actor, a_player) &&
		       a_actor->GetPosition().GetDistance(a_player->GetPosition()) <= a_reach && a_actor->IsHostileToActor(a_player);
	}

	bool Standing(RE::Actor* a_actor)
	{
		return a_actor && !a_actor->IsDead() && !a_actor->IsDisabled() && !a_actor->IsDeleted();
	}

	RE::Actor* CombatTarget(RE::Actor* a_actor)
	{
		const auto t = a_actor->GetActorRuntimeData().currentCombatTarget.get();
		return t && !t->IsDead() ? t.get() : nullptr;
	}

	// Per soldier: 0 gone (None, disabled or deleted), 1 standing, 2 dead; +4 in combat, +8 has a living combat
	// target, +16 left behind (not loaded, elsewhere, or further than a_leash game units from the player).
	std::vector<std::int32_t> ArmyStatus(RE::StaticFunctionTag*, std::vector<RE::Actor*> a_units, float a_leash)
	{
		std::vector<std::int32_t> out;
		out.reserve(a_units.size());
		const auto player = RE::PlayerCharacter::GetSingleton();
		for (const auto u : a_units) {
			std::int32_t f = 0;
			if (u && !u->IsDisabled() && !u->IsDeleted()) {
				f = u->IsDead() ? 2 : 1;
				if (f == 1) {
					if (u->IsInCombat()) {
						f |= 4;
					}
					if (CombatTarget(u)) {
						f |= 8;
					}
					if (player && (!u->Is3DLoaded() || !SameSpace(u, player) ||
									  u->GetPosition().GetDistance(player->GetPosition()) > a_leash)) {
						f |= 16;
					}
				}
			}
			out.push_back(f);
		}
		return out;
	}

	// The Legion's target among the enemies within a_radius game units of the player (None if none). a_mode 0:
	// the nearest. 1 (with its commander): a strong enemy first (a boss, a dragon, or anyone at least the
	// player's level; the highest level wins), otherwise the biggest group (the most enemies within a_group
	// game units of it); the nearer one on a tie.
	RE::Actor* PickFoe(RE::StaticFunctionTag*, float a_radius, std::int32_t a_mode, float a_group,
		RE::BGSLocationRefType* a_boss, RE::TESRace* a_priest, RE::BGSKeyword* a_dragon)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player) {
			return nullptr;
		}
		const auto foes = FoesNear(player, a_radius, a_boss, a_priest, a_dragon);
		const int  mine = player->GetLevel();
		RE::Actor* best = nullptr;
		double     bestScore = -1.0e12;
		for (const auto& f : foes) {
			double score = -f.dist;
			if (a_mode == 1) {
				if (f.boss || f.actor->GetLevel() >= mine) {
					score += 1.0e6 + f.actor->GetLevel() * 1000.0;
				} else {
					int n = 0;
					for (const auto& g : foes) {
						if (g.actor->GetPosition().GetDistance(f.actor->GetPosition()) <= a_group) {
							++n;
						}
					}
					score += n * 10000.0;
				}
			}
			if (score > bestScore) {
				bestScore = score;
				best = f.actor;
			}
		}
		return best;
	}

	// The Swarm's targeting. a_units / a_squad / a_role: WAY_Army's soldiers, their squads (-1 none) and roles
	// (1 archer, 2 mage, 3 guardian, 4 commander); a_targets: each squad's enemy so far. Squads keep a living
	// enemy within 1.5 x a_seek; a squad without one takes the enemy the fewest squads hunt, not a boss or dragon
	// while anything else stands, near the squad (within a_near of its soldiers' middle) before far, the lowest
	// Health first. The commander (and his guardians once he has fallen) take the nearest enemy within a_defend.
	// A soldier is given an order only if it has no living enemy of its own, or (archers and mages, or anyone
	// not at arm's length from its enemy) when its squad has a new one. Returns the orders (None = leave it),
	// one per soldier, then the squads' enemies; empty when no enemy is within a_seek.
	std::vector<RE::Actor*> SwarmOrders(RE::StaticFunctionTag*, std::vector<RE::Actor*> a_units, std::vector<std::int32_t> a_squad,
		std::vector<std::int32_t> a_role, std::vector<RE::Actor*> a_targets, float a_seek, float a_defend, float a_near,
		RE::BGSLocationRefType* a_boss, RE::TESRace* a_priest, RE::BGSKeyword* a_dragon)
	{
		std::vector<RE::Actor*> out;
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player) {
			return out;
		}
		auto foes = FoesNear(player, a_seek, a_boss, a_priest, a_dragon);
		if (foes.empty()) {
			return out;
		}
		const std::size_t n = a_units.size();
		const std::size_t squads = a_targets.size();
		out.assign(n + squads, nullptr);
		std::vector<RE::Actor*> target(a_targets);
		std::vector<bool>       fresh(squads, false);
		for (std::size_t s = 0; s < squads; ++s) {
			if (!LiveFoe(target[s], player, a_seek * 1.5f)) {
				target[s] = nullptr;
				continue;
			}
			for (auto& f : foes) {
				if (f.actor == target[s]) {
					++f.load;
				}
			}
		}
		for (std::size_t s = 0; s < squads; ++s) {
			if (target[s]) {
				continue;
			}
			RE::NiPoint3 mid{};
			int          alive = 0;
			for (std::size_t i = 0; i < n && i < a_squad.size(); ++i) {
				if (a_squad[i] == static_cast<std::int32_t>(s) && Standing(a_units[i])) {
					const auto p = a_units[i]->GetPosition();
					mid.x += p.x;
					mid.y += p.y;
					mid.z += p.z;
					++alive;
				}
			}
			if (alive == 0) {
				continue;
			}
			mid.x /= alive;
			mid.y /= alive;
			mid.z /= alive;
			Foe* best = nullptr;
			auto key = [&](const Foe& f) {
				return std::make_tuple(f.load, f.boss, f.actor->GetPosition().GetDistance(mid) > a_near, f.health);
			};
			for (auto& f : foes) {
				if (!best || key(f) < key(*best)) {
					best = &f;
				}
			}
			target[s] = best->actor;
			fresh[s] = true;
			++best->load;
			SKSE::log::info("[script] Summon the Swarm: squad {} hunts {} ({:08X}, Health {:.0f}, {:.0f} m from you; {} squad(s) on it, {} enemies within {:.0f} m)",
				s + 1, best->actor->GetDisplayFullName(), best->actor->GetFormID(), best->health, best->dist / 70.0f, best->load,
				foes.size(), a_seek / 70.0f);
		}
		RE::Actor* nearest = nullptr;
		float      nearestDist = a_defend;
		for (const auto& f : foes) {
			if (f.dist <= nearestDist) {
				nearestDist = f.dist;
				nearest = f.actor;
			}
		}
		bool commander = false;
		for (std::size_t i = 0; i < n && i < a_role.size(); ++i) {
			if (a_role[i] == 4 && Standing(a_units[i])) {
				commander = true;
			}
		}
		for (std::size_t i = 0; i < n; ++i) {
			const auto u = a_units[i];
			if (!Standing(u) || i >= a_squad.size() || i >= a_role.size()) {
				continue;
			}
			const std::int32_t sq = a_squad[i];
			const std::int32_t role = a_role[i];
			RE::Actor*         want = nearest;
			if (sq >= 0 && static_cast<std::size_t>(sq) < squads) {
				want = target[sq];
			} else if (role == 3 && commander) {
				want = nullptr;  // the guardians stay by the commander
			}
			if (!want) {
				continue;
			}
			const auto now = CombatTarget(u);
			const bool ranged = role == 1 || role == 2;
			if (!now || (sq >= 0 && fresh[sq] && now != want &&
							(ranged || u->GetPosition().GetDistance(now->GetPosition()) > 280.0f))) {  // 4 m
				out[i] = want;
			}
		}
		for (std::size_t s = 0; s < squads; ++s) {
			out[n + s] = target[s];
		}
		return out;
	}

	// Good chains (0.15.0): the player's followers and summons within a_radius game units of a_center
	// (The freezing Argonian shares potions with them). Loaded, living actors only. Read only.
	std::vector<RE::Actor*> GetAlliesNear(RE::StaticFunctionTag*, RE::TESObjectREFR* a_center, float a_radius)
	{
		std::vector<RE::Actor*> out;
		const auto player = RE::PlayerCharacter::GetSingleton();
		const auto lists = RE::ProcessLists::GetSingleton();
		if (!player || !lists || !a_center) {
			return out;
		}
		const auto center = a_center->GetPosition();
		for (const auto& handle : lists->highActorHandles) {
			const auto actor = handle.get();
			if (!actor || actor.get() == player || actor->IsDead() ||
				actor->GetPosition().GetDistance(center) > a_radius) {
				continue;
			}
			const auto boss = actor->GetCommandingActor();
			if (actor->IsPlayerTeammate() || (boss && boss.get() == player)) {
				out.push_back(actor.get());
			}
		}
		return out;
	}

	// Good chains (0.15.0): a potion or poison takes effect on a_target, as if drunk / struck, at
	// a_effectiveness (1 = as it is, 3 = three times as strong). A potion is drunk by a_target itself;
	// a poison is cast by a_source (who gets the blame). Uses the game's own instant cast, like the
	// console's "cast" command; nothing is hooked.
	void CastPotion(RE::StaticFunctionTag*, RE::AlchemyItem* a_potion, RE::Actor* a_source, RE::Actor* a_target,
		float a_effectiveness)
	{
		if (!a_potion || !a_source || !a_target || a_target->IsDead()) {
			return;
		}
		const bool poison = a_potion->IsPoison();
		RE::Actor* caster = poison ? a_source : a_target;
		if (const auto magic = caster->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)) {
			magic->CastSpellImmediate(a_potion, false, a_target, (std::max)(a_effectiveness, 0.0f), false, 0.0f, a_source);
			SKSE::log::info("{} {} on {} (x{})", poison ? "Poison" : "Potion", a_potion->GetName(), a_target->GetName(),
				a_effectiveness);
		}
	}

	// Step 4a.1 (0.17.1): perks for the summons the mod places by script (Bone Ship). The game only runs
	// Conjuration perks on its own summoning, so we ask it the same question it asks there, through its
	// perk entry point function (no hook): whatever perk mod is installed (vanilla, Ordinator...) answers.
	// Mod Spell Duration's arguments are (perk owner, spell, target): perk mods put spell conditions on
	// the second tab and actor conditions on the third.
	float GetPerkSpellDuration(RE::StaticFunctionTag*, RE::SpellItem* a_spell, float a_base)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player || !a_spell) {
			return a_base;
		}
		float value = a_base;
		RE::Actor* target = player;
		RE::BGSEntryPoint::HandleEntryPoint(RE::BGSEntryPoint::ENTRY_POINT::kModSpellDuration, player, a_spell, target,
			&value);
		if (!std::isfinite(value) || value < 0.0f) {
			value = a_base;
		}
		SKSE::log::info("Perks on {}: {} s becomes {} s", a_spell->GetName(), a_base, value);
		return value;
	}

	// The spell the player's perks put on a raised or summoned undead (vanilla Dark Souls, Ordinator's
	// version of it): Apply Reanimate Spell, as the game asks when it raises one. An ability goes on
	// a_target; any other spell is cast on it by the player. Returns its name, or "" for none.
	RE::BSFixedString ApplyPerkReanimateSpell(RE::StaticFunctionTag*, RE::SpellItem* a_spell, RE::Actor* a_target)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player || !a_spell || !a_target || a_target->IsDead()) {
			return "";
		}
		RE::SpellItem* extra = nullptr;
		RE::BGSEntryPoint::HandleEntryPoint(RE::BGSEntryPoint::ENTRY_POINT::kApplyReanimateSpell, player, a_spell,
			a_target, &extra);
		if (!extra) {
			return "";
		}
		if (extra->GetSpellType() == RE::MagicSystem::SpellType::kAbility) {
			a_target->AddSpell(extra);
		} else if (const auto magic = player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)) {
			magic->CastSpellImmediate(extra, false, a_target, 1.0f, false, 0.0f, player);
		}
		SKSE::log::info("Perks on {}: {} gets {}", a_spell->GetName(), a_target->GetName(), extra->GetName());
		return extra->GetName();
	}

	// Build 4c (0.19.0): every living actor within a_radius of a_center but the player, hostile or not
	// (Foxy's small animals). Read only, like GetHostilesNear.
	std::vector<RE::Actor*> GetActorsNear(RE::StaticFunctionTag*, RE::TESObjectREFR* a_center, float a_radius)
	{
		std::vector<RE::Actor*> out;
		const auto player = RE::PlayerCharacter::GetSingleton();
		const auto lists = RE::ProcessLists::GetSingleton();
		if (!player || !lists || !a_center) {
			return out;
		}
		const auto center = a_center->GetPosition();
		for (const auto& handle : lists->highActorHandles) {
			const auto actor = handle.get();
			if (actor && actor.get() != player && !actor->IsDead() && actor->GetPosition().GetDistance(center) <= a_radius) {
				out.push_back(actor.get());
			}
		}
		return out;
	}

	// Good chains (0.15.2): the poison the player put on a_target within the last a_maxAge seconds (one of its
	// effects is still on them, cast by the player), or None. A poisoned weapon hit is reported as a plain
	// weapon hit and the poison is used up by then, so this is how The freezing Argonian sees it. Read only.
	RE::AlchemyItem* GetPlayerPoisonOn(RE::StaticFunctionTag*, RE::Actor* a_target, float a_maxAge)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player || !a_target) {
			return nullptr;
		}
		const auto magic = a_target->AsMagicTarget();
		const auto list = magic ? magic->GetActiveEffectList() : nullptr;
		if (!list) {
			return nullptr;
		}
		for (const auto effect : *list) {
			if (!effect || !effect->spell || effect->elapsedSeconds > a_maxAge) {
				continue;
			}
			const auto caster = effect->caster.get();
			const auto item = effect->spell->As<RE::AlchemyItem>();
			if (caster && caster.get() == player && item && item->IsPoison()) {
				return item;
			}
		}
		return nullptr;
	}

	// Good chains build 3 (0.16.0): % faster attacks of a kind ("all", "melee", "bow", "unarmed",
	// "spell_hand", "vs_undead", "vs_vampire"); negative = slower (Stiff Fingers).
	void SetAttackSpeed(RE::StaticFunctionTag*, RE::BSFixedString a_kind, float a_percent)
	{
		for (std::size_t k = 0; k < kAttackKinds; ++k) {
			// Papyrus strings are case-insensitive (another script's "Melee" may arrive)
			if (_stricmp(ATTACK_KIND_NAMES[k].data(), a_kind.c_str()) == 0) {
				if (g_attack[k].exchange(a_percent, std::memory_order_relaxed) != a_percent) {
					SKSE::log::info("Attack speed {} {}%", ATTACK_KIND_NAMES[k], a_percent);
				}
				return;
			}
		}
		SKSE::log::warn("Attack speed: unknown kind {}", a_kind.c_str());
	}

	// Rage against the dead: hostile undead within a_meters of the player attack a_percent slower (two
	// distances: the second perk's and its Mastery's; the strongest one that reaches applies).
	void SetUndeadAttackSlow(RE::StaticFunctionTag*, std::int32_t a_slot, float a_meters, float a_percent)
	{
		if (a_slot < 0 || a_slot > 1) {
			return;
		}
		const bool newMeters = g_slowMeters[a_slot].exchange(a_meters, std::memory_order_relaxed) != a_meters;
		const bool newPct = g_slowPct[a_slot].exchange(a_percent, std::memory_order_relaxed) != a_percent;
		if (newMeters || newPct) {
			SKSE::log::info("Undead attack {}% slower within {} m", a_percent, a_meters);
		}
	}

	// Summon the Swarm (0.22.0): the commander's aura. a_center None (or a_percent 0) ends it.
	void SetArmyHaste(RE::StaticFunctionTag*, RE::Actor* a_center, float a_meters, float a_percent)
	{
		const RE::ActorHandle handle = a_center && a_percent > 0.0f ? a_center->GetHandle() : RE::ActorHandle();
		bool changed;
		{
			std::unique_lock lock(g_hasteLock);
			changed = g_hasteCenter != handle;
			g_hasteCenter = handle;
		}
		g_hasteMeters.store(a_meters, std::memory_order_relaxed);
		changed = g_hastePct.exchange(handle ? a_percent : 0.0f, std::memory_order_relaxed) != (handle ? a_percent : 0.0f) || changed;
		if (changed) {
			if (handle) {
				SKSE::log::info("Army haste: allies within {} m of {} attack {}% faster", a_meters, a_center->GetDisplayFullName(), a_percent);
			} else {
				SKSE::log::info("Army haste: off");
			}
		}
	}

	// WAY_ChainAuras says when a hostile undead / vampire is within 5 m ("undead" / "vampire").
	void SetFoeNear(RE::StaticFunctionTag*, RE::BSFixedString a_kind, bool a_near)
	{
		if (_stricmp(a_kind.c_str(), "undead") == 0) {
			if (g_undeadNear.exchange(a_near, std::memory_order_relaxed) != a_near) {
				SKSE::log::info("A hostile undead is near: {}", a_near ? "yes" : "no");
			}
		} else if (_stricmp(a_kind.c_str(), "vampire") == 0) {
			if (g_vampireNear.exchange(a_near, std::memory_order_relaxed) != a_near) {
				SKSE::log::info("A hostile vampire is near: {}", a_near ? "yes" : "no");
			}
		}
	}

	// The Testing page's switch, and what the player's hands are at right now.
	void SetAttackSpeedOn(RE::StaticFunctionTag*, bool a_on)
	{
		if (g_attackOn.exchange(a_on, std::memory_order_relaxed) != a_on) {
			SKSE::log::info("Attack-speed hook {}", a_on ? "on" : "off (the Testing page)");
		}
	}

	bool IsAttackSpeedOn(RE::StaticFunctionTag*)
	{
		return g_attackOn.load(std::memory_order_relaxed);
	}

	RE::BSFixedString GetAttackSpeedInfo(RE::StaticFunctionTag*)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player) {
			return "";
		}
		const auto line = std::format("right x{:.2f}, left x{:.2f}{}{}{}", PlayerAttackFactor(player, false),
			PlayerAttackFactor(player, true), g_attackOn.load() ? "" : " (hook off)",
			g_undeadNear.load() ? ", undead near" : "", g_vampireNear.load() ? ", vampire near" : "");
		return RE::BSFixedString(line);
	}

	// Casting faster by keyword (dual = only while both hands hold such a spell, not dual-casting).
	void SetKeywordCastSpeed(RE::StaticFunctionTag*, RE::BGSKeyword* a_keyword, float a_percent, bool a_dual)
	{
		if (!a_keyword) {
			return;
		}
		for (std::size_t i = 0; i < CAST_KEYWORDS; ++i) {
			RE::BGSKeyword* expected = nullptr;
			if (g_castKw[i].load() == a_keyword || g_castKw[i].compare_exchange_strong(expected, a_keyword)) {
				if ((a_dual ? g_dualKwPct[i] : g_castKwPct[i]).exchange(a_percent, std::memory_order_relaxed) != a_percent) {
					SKSE::log::info("Casting {}% faster with {}{}", a_percent, a_keyword->GetFormEditorID(),
						a_dual ? " in both hands" : "");
				}
				return;
			}
		}
		SKSE::log::warn("Casting speed: no free keyword slot");
	}

	void SetWeaponHandCastSpeed(RE::StaticFunctionTag*, float a_percent)
	{
		if (g_weaponHandCast.exchange(a_percent, std::memory_order_relaxed) != a_percent) {
			SKSE::log::info("Casting {}% faster with a one-handed weapon in the other hand", a_percent);
		}
	}

	// Testing (0.9.1): Papyrus writes a line to WhoAreYou.log, so in-game tests can be checked
	// without Papyrus logging.
	void Log(RE::StaticFunctionTag*, RE::BSFixedString a_line)
	{
		SKSE::log::info("[script] {}", a_line.c_str());
	}

	void SetCastSlow(RE::StaticFunctionTag*, float a_factor)
	{
		g_castSlow.store(std::clamp(a_factor, 1.0f, 5.0f), std::memory_order_relaxed);
		SKSE::log::info("Spell charge time x{}", a_factor);
	}

	void SetCraftWatch(RE::StaticFunctionTag*, bool a_forge, bool a_alchemy)
	{
		g_watchForge.store(a_forge, std::memory_order_relaxed);
		g_watchAlchemy.store(a_alchemy, std::memory_order_relaxed);
		SKSE::log::info("Crafting watch: forge {}, alchemy {}", a_forge, a_alchemy);
	}

	void SetHarvestLoss(RE::StaticFunctionTag*, float a_percent)
	{
		g_harvestLoss.store(std::clamp(a_percent, 0.0f, 100.0f), std::memory_order_relaxed);
		SKSE::log::info("Harvest loss {}%", a_percent);
	}

	void SetSchoolCastSpeed(RE::StaticFunctionTag*, RE::BSFixedString a_school, float a_percent)
	{
		static constexpr std::array<std::string_view, 5> names{ "Alteration", "Conjuration", "Destruction", "Illusion",
			"Restoration" };
		for (std::size_t i = 0; i < names.size(); ++i) {
			if (_stricmp(a_school.c_str(), names[i].data()) == 0) {
				const float clamped = std::clamp(a_percent, 0.0f, MAX_PERCENT);
				if (g_schoolPercent[i].exchange(clamped, std::memory_order_relaxed) != clamped) {
					SKSE::log::info("{} casting speed bonus set to {}%", names[i], clamped);
				}
				return;
			}
		}
		SKSE::log::warn("Unknown school '{}'", a_school.c_str());
	}

	void SetHarvestDouble(RE::StaticFunctionTag*, float a_percent)
	{
		g_harvestDouble.store(std::clamp(a_percent, 0.0f, 100.0f), std::memory_order_relaxed);
		SKSE::log::info("Harvest double {}%", a_percent);
	}

	void SetHarvestMore(RE::StaticFunctionTag*, std::int32_t a_times, float a_percent)
	{
		if (a_times < 3 || a_times > 5) {
			return;
		}
		g_harvestMore[a_times - 3].store(std::clamp(a_percent, 0.0f, 100.0f), std::memory_order_relaxed);
		SKSE::log::info("Harvest x{} {}%", a_times, a_percent);
	}

	// ------------------------------------------------------------------ Stage 4 step 5a (0.24.0)
	// Docs/Stage4_Step5_Research.md. The useful lockpick B (a breaking lockpick may open the lock), Bending
	// the world A Mastery (where the player's Magelight landed), East Empire sailor (holding your breath
	// longer), and the log-only research: what the game reports while crafting, picking locks, hitting
	// things, and as magic effects land. Research lines start with "Research:" and are written only while the
	// Testing page's switch is on (the switch is kept in the save; WAY_ChainAuras sends it again after a load).
	std::atomic<float> g_lockBreakOpen{ 0.0f };  // % chance a breaking lockpick opens the lock

	constexpr RE::FormID LOCKPICK = 0x0000000A;

	const char* OpenMenuName()
	{
		const auto ui = RE::UI::GetSingleton();
		if (!ui) {
			return "";
		}
		for (const auto name : { "Crafting Menu", "Lockpicking Menu", "BarterMenu", "ContainerMenu", "InventoryMenu" }) {
			if (ui->IsMenuOpen(name)) {
				return name;
			}
		}
		return "";
	}

	// Things entering or leaving the player's pack: a lockpick breaking (lockpicking menu open), and for the
	// research what leaves or comes in while crafting or picking a lock.
	class ContainerSink final : public RE::BSTEventSink<RE::TESContainerChangedEvent>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::TESContainerChangedEvent* a_event,
			RE::BSTEventSource<RE::TESContainerChangedEvent>*) override
		{
			if (!a_event || (a_event->oldContainer != 0x14 && a_event->newContainer != 0x14)) {
				return RE::BSEventNotifyControl::kContinue;
			}
			if (g_weightRules.load(std::memory_order_relaxed)) {
				PackChanged();  // 0.24.18: the pack weight is worked out again
			}
			const bool research = g_research.load(std::memory_order_relaxed);
			const float open = g_lockBreakOpen.load(std::memory_order_relaxed);
			if (!research && open <= 0.0f) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const auto ui = RE::UI::GetSingleton();
			const bool picking = ui && ui->IsMenuOpen(RE::LockpickingMenu::MENU_NAME);
			if (research) {
				const std::string menu = OpenMenuName();
				if (menu == "Crafting Menu" || menu == "Lockpicking Menu") {
					const auto item = RE::TESForm::LookupByID(a_event->baseObj);
					SKSE::log::info("Research: {} {} x{} ({:08X}, {}) while the {} is open",
						a_event->oldContainer == 0x14 ? "left your pack:" : "came into your pack:",
						item ? item->GetName() : "?", a_event->itemCount, a_event->baseObj,
						item ? RE::FormTypeToString(item->GetFormType()) : "?", menu);
				}
			}
			if (open > 0.0f && picking && a_event->oldContainer == 0x14 && a_event->baseObj == LOCKPICK &&
				a_event->itemCount > 0) {
				static std::mt19937 rng{ std::random_device{}() };
				std::uniform_real_distribution<float> roll(0.0f, 100.0f);
				const float r = roll(rng);
				SKSE::log::info("Lucky break: a lockpick broke, roll {:.1f} (needs below {:.1f})", r, open);
				if (r < open) {
					SKSE::GetTaskInterface()->AddTask([]() {
						const auto target = RE::LockpickingMenu::GetTargetReference();
						const auto lock = target ? target->GetLock() : nullptr;
						if (!lock || !lock->IsLocked()) {
							SKSE::log::info("Lucky break: nothing locked to open");
							return;
						}
						lock->SetLocked(false);
						target->AddChange(RE::TESObjectREFR::ChangeFlags::kLockExtra);  // 0.24.14: kept in the save
						if (const auto queue = RE::UIMessageQueue::GetSingleton()) {
							queue->AddMessage(RE::LockpickingMenu::MENU_NAME, RE::UI_MESSAGE_TYPE::kHide, nullptr);
						}
						SKSE::log::info("Lucky break: opened {} ({:08X})", target->GetName(), target->GetFormID());
						SKSE::ModCallbackEvent e{ "WAY_LockLucky", "", 0.0f, target.get() };
						SKSE::GetModCallbackEventSource()->SendEvent(&e);  // WAY_ChainAuras shows the message
					});
				}
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	ContainerSink g_containerSink;

	// ------------------------------------------------------------------ Stage 4 step 5d (0.24.14): combat
	// The useful lockpick B Mastery: a melee hit on a locked chest may break it open (the hit event).
	// The ice cream prank B / B Mastery: Illusion spells' areas are bigger (the spell records, for everyone).
	// Kinship with the dead B (0.24.16, Rusted-1: "spawn two weak skeletons who will fight for you"): raising a
	// corpse with a Novice or Apprentice spell (AdjustActiveEffect below sees it land) sends WAY_UndeadRaised;
	// WAY_GoodChains places the skeletons. (0.24.14/15 raised a second corpse instead; it never rose.)
	std::atomic<float> g_lockHitOpen{ 0.0f };   // % chance per melee hit
	std::atomic<float> g_illusionArea{ 0.0f };  // % bigger
	std::atomic<float> g_raisedSkeletons{ 0.0f };  // skeletons per raise; 0 = off
	std::atomic<long long> g_raisedLast{ 0 };      // ms (steady clock) of the last raise that sent skeletons

	void TryLockHit(const RE::TESHitEvent* a_event)
	{
		const float pct = g_lockHitOpen.load(std::memory_order_relaxed);
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (pct <= 0.0f || !player || !a_event->target || !a_event->cause || a_event->cause.get() != player) {
			return;
		}
		const auto target = a_event->target.get();
		const auto base = target->GetBaseObject();
		const auto lock = target->GetLock();
		if (!base || !base->Is(RE::FormType::Container) || !lock || !lock->IsLocked() ||
			lock->GetLockLevel(target) == RE::LOCK_LEVEL::kRequiresKey) {
			return;
		}
		const auto weapon = RE::TESForm::LookupByID<RE::TESObjectWEAP>(a_event->source);
		using W = RE::WEAPON_TYPE;
		const auto type = weapon ? weapon->GetWeaponType() : W::kHandToHandMelee;
		if (type < W::kOneHandSword || type > W::kTwoHandAxe) {
			return;  // swords to warhammers; not fists, bows or staffs
		}
		static std::mt19937 rng{ std::random_device{}() };
		std::uniform_real_distribution<float> roll(0.0f, 100.0f);
		const float r = roll(rng);
		SKSE::log::info("Lock hit: {} ({:08X}) with {}, roll {:.1f} (needs below {:.1f})", target->GetName(),
			target->GetFormID(), weapon->GetName(), r, pct);
		if (r >= pct) {
			return;
		}
		const RE::ObjectRefHandle handle = target->GetHandle();
		SKSE::GetTaskInterface()->AddTask([handle]() {
			const auto ref = handle.get();
			const auto lk = ref ? ref->GetLock() : nullptr;
			if (!lk || !lk->IsLocked()) {
				return;
			}
			lk->SetLocked(false);
			ref->AddChange(RE::TESObjectREFR::ChangeFlags::kLockExtra);  // kept in the save
			SKSE::log::info("Lock hit: broke {} ({:08X}) open", ref->GetName(), ref->GetFormID());
			SKSE::ModCallbackEvent e{ "WAY_LockHit", "", 0.0f, ref.get() };
			SKSE::GetModCallbackEventSource()->SendEvent(&e);  // WAY_PlayerAlias shows the message
		});
	}

	// The Illusion effects that cover an area, with their own areas (noted once; the game keeps the records in
	// memory, so a load in the same session starts from what we left: always work from these). Main thread only.
	std::vector<std::pair<RE::Effect*, std::uint32_t>> g_illusionAreas;
	bool  g_illusionScanned = false;
	float g_illusionApplied = 0.0f;

	void ApplyIllusionArea()
	{
		const float pct = g_illusionArea.load(std::memory_order_relaxed);
		if (!g_illusionScanned) {
			g_illusionScanned = true;
			if (const auto data = RE::TESDataHandler::GetSingleton()) {
				for (const auto spell : data->GetFormArray<RE::SpellItem>()) {
					if (!spell || spell->GetSpellType() != RE::MagicSystem::SpellType::kSpell) {
						continue;
					}
					for (const auto effect : spell->effects) {
						if (effect && effect->baseEffect && effect->effectItem.area > 0 &&
							effect->baseEffect->GetMagickSkill() == RE::ActorValue::kIllusion) {
							g_illusionAreas.emplace_back(effect, effect->effectItem.area);
						}
					}
				}
			}
			SKSE::log::info("Illusion areas: {} spell effects cover an area", g_illusionAreas.size());
		}
		if (pct == g_illusionApplied) {
			return;
		}
		for (const auto& [effect, area] : g_illusionAreas) {
			effect->effectItem.area = static_cast<std::uint32_t>(std::lround(area * (1.0f + pct / 100.0f)));
		}
		g_illusionApplied = pct;
		SKSE::log::info("Illusion areas: {:.0f}% bigger ({} spell effects)", pct, g_illusionAreas.size());
	}

	void SetCombatBonuses(RE::StaticFunctionTag*, float a_lockHitPct, float a_areaPct, float a_skeletons)
	{
		g_lockHitOpen.store(std::clamp(a_lockHitPct, 0.0f, 100.0f), std::memory_order_relaxed);
		g_illusionArea.store(std::clamp(a_areaPct, 0.0f, 500.0f), std::memory_order_relaxed);
		g_raisedSkeletons.store(std::clamp(a_skeletons, 0.0f, 10.0f), std::memory_order_relaxed);
		SKSE::log::info("Combat: lock hit {}%, Illusion areas +{}%, {} skeletons when you raise a corpse", a_lockHitPct,
			a_areaPct, a_skeletons);
		SKSE::GetTaskInterface()->AddTask([]() { ApplyIllusionArea(); });
	}

	// Research: hits on something that isn't a person (The useful lockpick B Mastery: hitting a locked chest).
	class HitSink final : public RE::BSTEventSink<RE::TESHitEvent>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::TESHitEvent* a_event, RE::BSTEventSource<RE::TESHitEvent>*) override
		{
			if (a_event) {
				TryLockHit(a_event);  // 0.24.14
			}
			if (!g_research.load(std::memory_order_relaxed) || !a_event || !a_event->target) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const auto target = a_event->target.get();
			if (target->As<RE::Actor>()) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const auto base = target->GetBaseObject();
			const auto source = RE::TESForm::LookupByID(a_event->source);
			const auto lock = target->GetLock();
			SKSE::log::info("Research: hit {} ({:08X}, base type {}, {}) by {} with {}",
				target->GetName(), target->GetFormID(), base ? RE::FormTypeToString(base->GetFormType()) : "?",
				lock && lock->IsLocked() ? "locked" : "not locked",
				a_event->cause ? a_event->cause->GetName() : "?", source ? source->GetName() : "nothing");
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	HitSink g_hitSink;

	// Research: every magic effect as it lands, after the game (and perks) set its duration and magnitude:
	// does a drunk potion and a poison hit pass through here? (potions and poisons lasting longer, step 5c)
	struct AdjustActiveEffect
	{
		static void thunk(RE::ActorMagicCaster* a_caster, RE::ActiveEffect* a_effect, float a_power, bool a_arg3)
		{
			func(a_caster, a_effect, a_power, a_arg3);
			const auto player = RE::PlayerCharacter::GetSingleton();
			if (a_caster && a_effect && player && a_caster->actor == player && a_effect->spell) {
				// 0.29.0 (Stage 5d): Conquered spiders: Frostbite Venom you put on a target is stronger (after the
				// game and perks set its magnitude).
				const float mult = g_venomBoost.load(std::memory_order_relaxed);
				const auto venomId = g_venomId.load(std::memory_order_relaxed);
				if (mult > 1.0f && venomId != 0 && a_effect->spell->GetFormID() == venomId) {
					const float was = a_effect->magnitude;
					a_effect->magnitude = was * mult;
					const auto target = a_effect->target ? a_effect->target->GetTargetStatsObject() : nullptr;
					SKSE::log::info("Venom: {} on {}: magnitude {:.1f} instead of {:.1f} (x{})", a_effect->spell->GetName(),
						target ? target->GetName() : "?", a_effect->magnitude, was, mult);
				}
			}
			if (a_caster && a_effect && player && a_caster->actor == player && a_effect->duration > 0.0f) {
				// 0.24.13 (5c): potions and poisons the player made last longer. Made in the game = index FF;
				// bought and found ones (from a plugin) keep their time.
				const auto made = a_effect->spell ? a_effect->spell->As<RE::AlchemyItem>() : nullptr;
				if (made && !made->IsFood() && (made->GetFormID() >> 24) == 0xFF) {
					const float pct = (made->IsPoison() ? g_poisonLonger : g_potionLonger).load(std::memory_order_relaxed);
					if (pct > 0.0f) {
						const float was = a_effect->duration;
						a_effect->duration = was * (1.0f + pct / 100.0f);
						if (g_research.load(std::memory_order_relaxed)) {
							SKSE::log::info("Alchemy: {} of {} ({}) lasts {:.1f} s instead of {:.1f} (+{:.0f}%)",
								a_effect->GetBaseObject() ? a_effect->GetBaseObject()->GetName() : "?", made->GetName(),
								made->IsPoison() ? "your poison" : "your potion", a_effect->duration, was, pct);
						}
					}
				}
			}
			if (a_caster && a_effect && player && a_caster->actor == player &&
				g_raisedSkeletons.load(std::memory_order_relaxed) > 0.0f) {
				// 0.24.14 (5d): Kinship with the dead B. The player's Novice or Apprentice reanimate spell (its
				// effect's minimum skill under 50: Raise Zombie, Reanimate Corpse, and overhauls' spells alike).
				const auto mgef = a_effect->GetBaseObject();
				const auto spell = a_effect->spell ? a_effect->spell->As<RE::SpellItem>() : nullptr;
				if (mgef && spell && mgef->HasArchetype(RE::EffectSetting::Archetype::kReanimate) &&
					spell->GetSpellType() == RE::MagicSystem::SpellType::kSpell && mgef->GetMinimumSkillLevel() < 50) {
					const long long now = std::chrono::duration_cast<std::chrono::milliseconds>(
						std::chrono::steady_clock::now().time_since_epoch()).count();
					long long last = g_raisedLast.load(std::memory_order_relaxed);
					if (now - last >= 1000 && g_raisedLast.compare_exchange_strong(last, now)) {  // once per cast
						const float count = g_raisedSkeletons.load(std::memory_order_relaxed);
						SKSE::log::info("Raised skeletons: {} raised a body; {} skeletons rise", spell->GetName(), count);
						SKSE::GetTaskInterface()->AddTask([count]() {
							SKSE::ModCallbackEvent e{ "WAY_UndeadRaised", "", count, nullptr };
							SKSE::GetModCallbackEventSource()->SendEvent(&e);  // WAY_GoodChains places them
						});
					}
				}
			}
			if (!g_research.load(std::memory_order_relaxed) || !a_caster || !a_effect) {
				return;
			}
			const auto target = a_effect->target ? a_effect->target->GetTargetStatsObject() : nullptr;
			if (a_caster->actor != player && target != player) {  // target: 0.24.13 reads it from the MagicTarget
				return;
			}
			const auto spell = a_effect->spell;
			const auto potion = spell ? spell->As<RE::AlchemyItem>() : nullptr;
			const auto base = a_effect->GetBaseObject();
			SKSE::log::info("Research: effect {} of {} ({:08X}, {}) from {} on {}: {:.1f} s, magnitude {:.1f}, power {:.2f}",
				base ? base->GetName() : "?", spell ? spell->GetName() : "?", spell ? spell->GetFormID() : 0,
				potion ? (potion->IsPoison() ? "poison" : potion->IsFood() ? "food" : "potion") : "spell",
				a_caster->actor ? a_caster->actor->GetName() : "?", target ? target->GetName() : "?",
				a_effect->duration, a_effect->magnitude, a_power);
		}

		static inline REL::Relocation<decltype(thunk)> func;
		static constexpr std::size_t idx = 0x1C;
	};

	// Research: the first bytes of two game functions a later build may need to patch (Pockets and pouches),
	// read once at start-up. Reading only.
	void LogFunctionStart(const char* a_name, REL::RelocationID a_id)
	{
		const auto address = a_id.address();
		if (!address) {
			SKSE::log::info("Research: {} not found", a_name);
			return;
		}
		const auto bytes = reinterpret_cast<const std::uint8_t*>(address);
		std::string hex;
		for (std::size_t i = 0; i < 24; ++i) {
			hex += std::format("{:02X} ", bytes[i]);
		}
		SKSE::log::info("Research: {} at {:X} starts {}", a_name, address, hex);
	}

	// 0.24.17 (5e research): which module another mod's jump at the start of a game function goes to. Read only.
	void LogJumpOwner(const char* a_name, REL::RelocationID a_id)
	{
		const auto address = a_id.address();
		const auto bytes = address ? reinterpret_cast<const std::uint8_t*>(address) : nullptr;
		if (!bytes || bytes[0] != 0xFF || bytes[1] != 0x25 || *reinterpret_cast<const std::int32_t*>(bytes + 2) != 0) {
			SKSE::log::info("Research: {} has no 14-byte jump at its start", a_name);
			return;
		}
		const auto target = *reinterpret_cast<const std::uintptr_t*>(bytes + 6);
		HMODULE module = nullptr;
		wchar_t path[MAX_PATH]{};
		if (GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
				reinterpret_cast<LPCWSTR>(target), &module) && module) {
			GetModuleFileNameW(module, path, MAX_PATH);
		}
		std::string name;
		for (const wchar_t* c = path; *c; ++c) {
			name += *c < 128 ? static_cast<char>(*c) : '?';
		}
		const auto at = reinterpret_cast<const std::uint8_t*>(target);
		std::string hex;
		for (std::size_t i = 0; i < 24; ++i) {
			hex += std::format("{:02X} ", at[i]);
		}
		SKSE::log::info("Research: {}'s jump goes to {:X} in {} (+{:X}), which starts {}", a_name, target,
			name.empty() ? "memory no module owns (a hook library's own code)" : name,
			module ? target - reinterpret_cast<std::uintptr_t>(module) : 0, hex);
		if (module == nullptr) {
			// SafetyHook and others jump to a small piece of their own memory first; follow one more jump if it is one
			if (at[0] == 0xFF && at[1] == 0x25) {
				const auto next = at + 6 + *reinterpret_cast<const std::int32_t*>(at + 2);
				const auto target2 = *reinterpret_cast<const std::uintptr_t*>(next);
				HMODULE m2 = nullptr;
				wchar_t p2[MAX_PATH]{};
				if (GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
						reinterpret_cast<LPCWSTR>(target2), &m2) && m2) {
					GetModuleFileNameW(m2, p2, MAX_PATH);
				}
				std::string n2;
				for (const wchar_t* c = p2; *c; ++c) {
					n2 += *c < 128 ? static_cast<char>(*c) : '?';
				}
				SKSE::log::info("Research: ... which jumps on to {:X} in {}", target2, n2.empty() ? "no module" : n2);
			}
		}
	}

	// 0.24.18 (5e): the length of a game function's first instructions, if they are simple stack set-up ones
	// (pushes, "mov reg, rsp", "sub rsp", stores to the stack), so at least a_need bytes can be copied out whole.
	// 0 = something else (then nothing is hooked). None of these refer to other addresses, so a copy runs the same.
	std::size_t PrologueLength(const std::uint8_t* a_code, std::size_t a_need)
	{
		std::size_t n = 0;
		while (n < a_need) {
			const auto* b = a_code + n;
			if (b[0] >= 0x50 && b[0] <= 0x57) {  // push rax..rdi
				n += 1;
			} else if ((b[0] == 0x40 || b[0] == 0x41) && b[1] >= 0x50 && b[1] <= 0x57) {  // push with REX
				n += 2;
			} else if ((b[0] == 0x48 || b[0] == 0x4C) && b[1] == 0x8B && (b[2] == 0xC4 || b[2] == 0xDC || b[2] == 0xEC)) {
				n += 3;  // mov rax/r11/rbp, rsp
			} else if (b[0] == 0x48 && b[1] == 0x83 && b[2] == 0xEC) {  // sub rsp, imm8
				n += 4;
			} else if (b[0] == 0x48 && b[1] == 0x81 && b[2] == 0xEC) {  // sub rsp, imm32
				n += 7;
			} else if ((b[0] == 0x48 || b[0] == 0x4C) && b[1] == 0x89 && (b[2] & 0xC0) == 0x40 && (b[2] & 0x07) == 0x04 &&
					   b[3] == 0x24) {
				n += 5;  // mov [rsp+disp8], reg
			} else if ((b[0] == 0x48 || b[0] == 0x4C) && b[1] == 0x89 && (b[2] & 0xC0) == 0x40 && (b[2] & 0x07) != 0x04) {
				n += 4;  // mov [reg+disp8], reg
			} else {
				return 0;
			}
		}
		return n;
	}

	// 0.24.18 (5e): puts a_thunk at the start of a game function and returns what "the original" is now:
	// - another mod's 14-byte jump there (FF 25, like Scrambled Bugs' SafetyHook): its address is pointed at us,
	//   and the original becomes that mod's function, so both run (ours first);
	// - another mod's 5-byte jump (E9): ours replaces it and the original becomes where it went;
	// - the game's own start: its first whole instructions are copied out (PrologueLength) and run from there.
	// 0 = not hooked (logged).
	std::uintptr_t HookStart(std::uintptr_t a_address, std::uintptr_t a_thunk, const char* a_name)
	{
		const auto b = reinterpret_cast<const std::uint8_t*>(a_address);
		if (!b) {
			SKSE::log::error("{}: not found, not hooked", a_name);
			return 0;
		}
		auto& trampoline = SKSE::GetTrampoline();
		if (b[0] == 0xFF && b[1] == 0x25 && *reinterpret_cast<const std::int32_t*>(b + 2) == 0) {
			const auto next = *reinterpret_cast<const std::uintptr_t*>(b + 6);
			REL::safe_write(a_address + 6, a_thunk);
			SKSE::log::info("Hooked the start of {} in front of another mod's hook ({:X}); both run", a_name, next);
			return next;
		}
		if (b[0] == 0xE9) {
			const auto next = a_address + 5 + *reinterpret_cast<const std::int32_t*>(b + 1);
			trampoline.write_branch<5>(a_address, a_thunk);
			SKSE::log::info("Hooked the start of {} in front of another mod's jump ({:X}); both run", a_name, next);
			return next;
		}
		const std::size_t n = PrologueLength(b, 5);
		if (n == 0) {
			std::string hex;
			for (std::size_t i = 0; i < 16; ++i) {
				hex += std::format("{:02X} ", b[i]);
			}
			SKSE::log::error("{}: starts in a way this mod doesn't know ({}), not hooked", a_name, hex);
			return 0;
		}
		auto stub = static_cast<std::uint8_t*>(trampoline.allocate(n + 14));
		std::memcpy(stub, b, n);
		stub[n] = 0xFF;
		stub[n + 1] = 0x25;
		*reinterpret_cast<std::int32_t*>(stub + n + 2) = 0;
		*reinterpret_cast<std::uintptr_t*>(stub + n + 6) = a_address + n;
		trampoline.write_branch<5>(a_address, a_thunk);
		for (std::size_t i = 5; i < n; ++i) {
			REL::safe_write(a_address + i, std::uint8_t{ 0x90 });  // never reached
		}
		SKSE::log::info("Hooked the start of {} ({} bytes copied)", a_name, n);
		return reinterpret_cast<std::uintptr_t>(stub);
	}

	// ------------------------------------------------------------------ Stage 4 step 5e (0.24.18): Pockets and pouches
	// g_overMode: 2 = Deep Pockets (A): the player is never "over-encumbered" to anyone who asks, so they can run
	// and fast travel (the slowdown is a conditioned speed effect on A / A Mastery, switched by WAY_ChainAuras);
	// 1 = B: only while the map is open (fast travel). g_weightRules (bits): 1 = the starting bonus, items of 10 lb
	// or less weigh half; 2 = B, items under 10 lb weigh 1 lb; 4 = B Mastery, everything half and under 5 lb nothing.
	// Only items in the player's pack (the pack-weight hook below); the lowest weight of the rules that apply wins.
	// (g_overMode and g_weightRules are near the top: the pack watcher uses them too)

	// 0.24.17 (5e research): a watch-only hook at the start of Actor::IsOverEncumbered. For the player, with the
	// research log on, each place in SkyrimSE.exe (or another module) that asks is logged once with its answer,
	// and a count every 5 seconds. It always returns the game's own answer.
	struct OverEncumberedWatch
	{
		struct Asker
		{
			std::uint64_t yes = 0;
			std::uint64_t no = 0;
		};
		static inline std::mutex                                 lock;
		static inline std::unordered_map<std::uintptr_t, Asker>  askers;
		static inline std::chrono::steady_clock::time_point      lastSummary{};
		static inline bool                                       changed = false;

		static std::string Where(std::uintptr_t a_return)
		{
			HMODULE module = nullptr;
			wchar_t path[MAX_PATH]{};
			if (GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
					reinterpret_cast<LPCWSTR>(a_return), &module) && module) {
				GetModuleFileNameW(module, path, MAX_PATH);
			}
			std::string name;
			for (const wchar_t* c = path; *c; ++c) {
				name += *c < 128 ? static_cast<char>(*c) : '?';
			}
			const auto slash = name.find_last_of("\\/");
			return std::format("{}+{:X}", slash == std::string::npos ? (name.empty() ? "?" : name) : name.substr(slash + 1),
				module ? a_return - reinterpret_cast<std::uintptr_t>(module) : a_return);
		}

		static bool thunk(RE::Actor* a_this)
		{
			const bool result = func(a_this);
			if (g_research.load(std::memory_order_relaxed) && a_this && a_this == RE::PlayerCharacter::GetSingleton()) {
				const auto from = reinterpret_cast<std::uintptr_t>(_ReturnAddress());
				std::unique_lock guard(lock);
				auto& asker = askers[from];
				const bool first = result ? asker.yes == 0 : asker.no == 0;
				(result ? asker.yes : asker.no) += 1;
				changed = true;
				if (first) {
					SKSE::log::info("Over-encumbered check: {} asked about you: {}", Where(from), result ? "yes" : "no");
				}
				const auto now = std::chrono::steady_clock::now();
				if (now - lastSummary >= std::chrono::seconds(5)) {
					lastSummary = now;
					if (changed) {
						changed = false;
						std::string line;
						for (const auto& [at, n] : askers) {
							line += std::format("{} yes {} no {}; ", Where(at), n.yes, n.no);
						}
						SKSE::log::info("Over-encumbered check, counts so far: {}", line);
					}
				}
			}
			if (result && a_this && a_this == RE::PlayerCharacter::GetSingleton()) {  // 0.24.18: Pockets and pouches
				const int mode = g_overMode.load(std::memory_order_relaxed);
				if (mode == 2) {
					return false;
				}
				if (mode == 1) {
					const auto ui = RE::UI::GetSingleton();
					if (ui && ui->IsMenuOpen(RE::MapMenu::MENU_NAME)) {
						return false;
					}
				}
			}
			return result;
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	void InstallOverEncumberedWatch()
	{
		const auto original = HookStart(REL::RelocationID(36457, 37453).address(),
			reinterpret_cast<std::uintptr_t>(&OverEncumberedWatch::thunk), "Actor::IsOverEncumbered (Pockets and pouches; research log)");
		if (original) {
			OverEncumberedWatch::func = original;
		}
	}

	// 0.24.18: the game's own answer (the parts and the weights included), for WAY_ChainAuras' slowdown
	bool PlayerReallyOver(RE::StaticFunctionTag*)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player) {
			return false;
		}
		return OverEncumberedWatch::func.address() ? OverEncumberedWatch::func(player) : player->IsOverEncumbered();
	}

	// The pack-weight total: the game (and Scrambled Bugs, if it's there) work it out; for the player's pack we then
	// take off what the light items save. Worked out again only when the total or the pack changes.
	std::mutex    g_weightLock;
	std::uint64_t g_packGeneration = 1;  // bumped when something enters or leaves the pack, or is equipped
	std::uint64_t g_savedGeneration = 0;
	float         g_savedFor = -1.0f;
	float         g_saved = 0.0f;
	int           g_savedRules = 0;

	float PocketWeight(float a_weight, int a_rules)
	{
		float w = a_weight;
		if ((a_rules & 1) && a_weight <= 10.0f) {
			w = (std::min)(w, a_weight / 2.0f);
		}
		if ((a_rules & 2) && a_weight < 10.0f) {
			w = (std::min)(w, (std::min)(a_weight, 1.0f));
		}
		if (a_rules & 4) {
			w = (std::min)(w, a_weight < 5.0f ? 0.0f : a_weight / 2.0f);
		}
		return w;
	}

	float PackSavings(RE::PlayerCharacter* a_player, int a_rules)
	{
		float saved = 0.0f;
		for (const auto& [obj, data] : a_player->GetInventory()) {
			const auto count = data.first;
			const float w = obj ? obj->GetWeight() : 0.0f;
			if (count <= 0 || w <= 0.0f) {
				continue;
			}
			const float lighter = PocketWeight(w, a_rules);
			std::int32_t loose = count;
			if (obj->IsArmor() && data.second && data.second->IsWorn()) {
				// the worn copy counts as the game counts it (perks such as the Steed Stone's): never below what we'd make it
				float counted = w;
				RE::BGSEntryPoint::HandleEntryPoint(RE::BGSEntryPoint::ENTRY_POINT::kModArmorWeight, a_player, obj, &counted);
				saved += (std::max)(0.0f, counted - (std::min)(counted, lighter));
				loose -= 1;
			}
			saved += static_cast<float>(loose) * (w - lighter);
		}
		return saved;
	}

	struct InventoryWeight
	{
		static float thunk(RE::InventoryChanges* a_this)
		{
			const float total = func(a_this);
			const int rules = g_weightRules.load(std::memory_order_relaxed);
			const auto player = RE::PlayerCharacter::GetSingleton();
			if (!rules || !a_this || !player || a_this->owner != player) {
				return total;
			}
			static thread_local bool inside = false;
			if (inside) {
				return total;
			}
			std::unique_lock guard(g_weightLock);
			if (total != g_savedFor || g_packGeneration != g_savedGeneration || rules != g_savedRules) {
				inside = true;
				const float saved = PackSavings(player, rules);
				inside = false;
				if (g_research.load(std::memory_order_relaxed) && std::abs(saved - g_saved) >= 0.05f) {
					SKSE::log::info("Pockets: your pack weighs {:.1f} instead of {:.1f} (light items save {:.1f})",
						(std::max)(0.0f, total - saved), total, saved);
				}
				g_saved = saved;
				g_savedFor = total;
				g_savedGeneration = g_packGeneration;
				g_savedRules = rules;
			}
			return (std::max)(0.0f, total - g_saved);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	void PackChanged()
	{
		std::unique_lock guard(g_weightLock);
		++g_packGeneration;
	}

	class EquipSink final : public RE::BSTEventSink<RE::TESEquipEvent>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::TESEquipEvent* a_event, RE::BSTEventSource<RE::TESEquipEvent>*) override
		{
			if (a_event && a_event->actor && a_event->actor->IsPlayerRef() && g_weightRules.load(std::memory_order_relaxed)) {
				PackChanged();
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	EquipSink g_equipSink;

	void InstallPackWeightHook()
	{
		const auto original = HookStart(REL::RelocationID(15883, 16123).address(),
			reinterpret_cast<std::uintptr_t>(&InventoryWeight::thunk), "InventoryChanges::GetInventoryWeight (Pockets and pouches)");
		if (original) {
			InventoryWeight::func = original;
		}
	}

	void SetPockets(RE::StaticFunctionTag*, std::int32_t a_weightRules, std::int32_t a_overMode)
	{
		g_weightRules.store(a_weightRules & 7, std::memory_order_relaxed);
		g_overMode.store(std::clamp(a_overMode, 0, 2), std::memory_order_relaxed);
		PackChanged();
		SKSE::log::info("Pockets: weight rules {} (1 start, 2 B, 4 B Mastery), over-encumbered {} (0 normal, 1 fast travel "
						"from the map, 2 run and fast travel){}", a_weightRules, a_overMode,
			InventoryWeight::func.address() ? "" : "; the pack-weight hook is NOT in, so weights stay normal");
	}

	void InstallStep5Hooks()
	{
		REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_ActorMagicCaster[0] };
		AdjustActiveEffect::func = vtbl.write_vfunc(AdjustActiveEffect::idx, AdjustActiveEffect::thunk);
		SKSE::log::info("Hooked ActorMagicCaster::AdjustActiveEffect (slot 0x1C; potions and poisons lasting longer, research log)");
		LogFunctionStart("Actor::IsOverEncumbered", REL::RelocationID(36457, 37453));
		LogFunctionStart("InventoryChanges::GetInventoryWeight", REL::RelocationID(15883, 16123));
		LogJumpOwner("InventoryChanges::GetInventoryWeight", REL::RelocationID(15883, 16123));  // 0.24.17
		InstallOverEncumberedWatch();                                                            // 0.24.17
		InstallPackWeightHook();                                                                 // 0.24.18
	}

	void SetLockBreakOpen(RE::StaticFunctionTag*, float a_percent)
	{
		g_lockBreakOpen.store(std::clamp(a_percent, 0.0f, 100.0f), std::memory_order_relaxed);
		SKSE::log::info("Lucky break: {}%", a_percent);
	}

	void SetResearchLog(RE::StaticFunctionTag*, bool a_on)
	{
		g_research.store(a_on, std::memory_order_relaxed);
		SKSE::log::info("Research log {}", a_on ? "on" : "off");
	}

	bool ResearchLogOn(RE::StaticFunctionTag*)
	{
		return g_research.load(std::memory_order_relaxed);
	}

	// Bending the world A Mastery: the living actors hostile to the player within a_radius game units of one of
	// the player's Magelights that has landed (stopped moving since the last call, about a second ago). A
	// Magelight is a projectile of the Light archetype; the game keeps them in its projectile lists.
	std::mutex                                          g_lightLock;
	std::unordered_map<std::uintptr_t, RE::NiPoint3>    g_lightLast;  // projectile -> where it was last time

	std::vector<RE::Actor*> MagelightFoes(RE::StaticFunctionTag*, float a_radius)
	{
		std::vector<RE::Actor*> out;
		const auto player = RE::PlayerCharacter::GetSingleton();
		const auto manager = RE::Projectile::Manager::GetSingleton();
		const auto lists = RE::ProcessLists::GetSingleton();
		if (!player || !manager || !lists) {
			return out;
		}
		const bool research = g_research.load(std::memory_order_relaxed);
		std::vector<RE::NiPoint3> landed;
		std::unordered_map<std::uintptr_t, RE::NiPoint3> now;
		{
			RE::BSSpinLockGuard guard(manager->projectileLock);
			for (const auto* array : { &manager->unlimited, &manager->limited }) {
				for (const auto& handle : *array) {
					const auto projectile = handle.get();
					if (!projectile) {
						continue;
					}
					auto& data = projectile->GetProjectileRuntimeData();
					const auto effect = data.avEffect;
					if (!effect || effect->GetArchetype() != RE::EffectSetting::Archetype::kLight ||
						data.shooter.get().get() != player) {
						continue;
					}
					const auto key = reinterpret_cast<std::uintptr_t>(projectile.get());
					const auto pos = projectile->GetPosition();
					now[key] = pos;
					std::scoped_lock lock(g_lightLock);
					const auto was = g_lightLast.find(key);
					const bool still = was != g_lightLast.end() && was->second.GetDistance(pos) < 1.0f;
					if (still) {
						landed.push_back(pos);
					}
					if (research) {
						SKSE::log::info("Research: Magelight at ({:.0f}, {:.0f}, {:.0f}), {}", pos.x, pos.y, pos.z,
							still ? "landed" : "moving");
					}
				}
			}
		}
		{
			std::scoped_lock lock(g_lightLock);
			g_lightLast = std::move(now);  // forget lights that are gone
		}
		if (landed.empty()) {
			return out;
		}
		for (const auto& handle : lists->highActorHandles) {
			const auto actor = handle.get();
			if (!actor || actor.get() == player || actor->IsDead() || !actor->IsHostileToActor(player)) {
				continue;
			}
			const auto pos = actor->GetPosition();
			for (const auto& light : landed) {
				if (pos.GetDistance(light) <= a_radius) {
					out.push_back(actor.get());
					break;
				}
			}
		}
		return out;
	}

	// East Empire sailor: while the breath timer runs down underwater, give back a_percent % of what it lost
	// since the last call (Papyrus calls this every second while the player swims).
	float g_breathLast = -1.0f;

	void StretchBreath(RE::StaticFunctionTag*, float a_percent)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		const auto process = player ? player->GetActorRuntimeData().currentProcess : nullptr;
		if (!process || a_percent <= 0.0f) {
			g_breathLast = -1.0f;
			return;
		}
		float now = process->GetBreathTimer();
		const float last = g_breathLast;
		if (last >= 0.0f && now < last) {
			const float back = (last - now) * a_percent / 100.0f;
			now += back;
			process->SetBreathTimer(now);
		}
		if (g_research.load(std::memory_order_relaxed)) {
			SKSE::log::info("Research: breath timer {:.2f} (last {:.2f})", now, last);
		}
		g_breathLast = now;
	}

	// ------------------------------------------------------------------ Stage 4 step 5 (0.24.2): extra arrows
	// Arrow through the window A (and its Mastery): each shot the player fires from a bow brings extra arrows.
	// Not crossbows (0.24.8, Rusted-1 after the 0.24.7 test: a crossbow firing one bolt is as it should be). They
	// use no ammo, carry no poison, and vanish after they hit (kDestroyAfterHit).
	// 0.24.5: no projectile hook (matching the player's arrow failed in this load order). 0.24.6: the extras
	// come from the game's own "the player shot a bow" event (TESPlayerBowShotEvent, the one behind Papyrus
	// OnPlayerBowShot), once per real shot, with the shot's real draw strength. 0.24.5 guessed the draw from
	// animation events and could guess "weak"; an arrow's speed scales with the draw (UESP: arrow speed *
	// fArrowSpeedMult * (fArrowWeakSpeed + (1 - fArrowWeakSpeed) * draw)). The extras are fired one frame later
	// (an SKSE task), from the bow's firing point, aimed the way the game aims the player's shot (the same
	// steps as the library's Projectile::LaunchArrow), fanned out sideways.
	std::atomic<int>   g_extraArrows{ 0 };     // how many extra arrows per shot (0 = off)
	std::atomic<float> g_arrowSpread{ 3.0f };  // degrees between neighbouring arrows

	void LaunchExtraArrows(int a_count, float a_spreadDeg, float a_power, RE::FormID a_weapon, RE::FormID a_ammo)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		if (!player || a_count <= 0 || !player->GetParentCell()) {
			return;
		}
		const auto right = player->GetEquippedObject(false);
		auto weap = right ? right->As<RE::TESObjectWEAP>() : nullptr;
		if (!weap || !weap->IsBow()) {
			const auto left = player->GetEquippedObject(true);
			weap = left ? left->As<RE::TESObjectWEAP>() : nullptr;
		}
		if (const auto shot = a_weapon ? RE::TESForm::LookupByID<RE::TESObjectWEAP>(a_weapon) : nullptr) {
			weap = shot;  // the bow the game says fired
		}
		auto ammo = player->GetCurrentAmmo();
		if (const auto shot = a_ammo ? RE::TESForm::LookupByID<RE::TESAmmo>(a_ammo) : nullptr) {
			ammo = shot;
		}
		if (!weap || !weap->IsBow() || !ammo || !ammo->GetRuntimeData().data.projectile) {
			return;  // bows only: a crossbow fires its one bolt
		}
		// where and which way: as Projectile::LaunchArrow does it (the bow's firing node, the actor's aim)
		RE::NiAVObject* fireNode = nullptr;
		if (const auto process = player->GetActorRuntimeData().currentProcess) {
			const auto& biped = player->GetCurrentBiped();
			fireNode = process->GetWeaponNode(biped);
		}
		RE::NiPoint3 origin;
		if (fireNode) {
			origin = fireNode->world.translate;
		} else {
			origin = player->GetPosition();
			origin.z += 96.0f;
		}
		// 0.24.7: aim at the crosshair. The 0.24.6 log showed the game's aim helper (Unk_A0), asked a frame
		// after the shot, pointing 50 to 70 degrees up. Now: the point the camera looks at, kArrowAimReach
		// units out, from the bow. If that is far from where the player aims (a camera mod, a wrong reading),
		// the player's own aim angles are used instead. Skyrim angles: X is pitch (negative = up), Z is heading.
		constexpr float kArrowAimReach = 4096.0f;  // picked: about 60 m, where the extras cross the crosshair line
		const float ownPitch = player->GetAimAngle();
		const float ownHeading = player->GetAimHeading();
		RE::Projectile::ProjectileRot aim{ ownPitch, ownHeading };
		const char* aimFrom = "the player's aim";
		const auto camera = RE::PlayerCamera::GetSingleton();
		if (camera && camera->cameraRoot) {
			const auto& cw = camera->cameraRoot->world;
			const RE::NiPoint3 forward{ cw.rotate.entry[0][1], cw.rotate.entry[1][1], cw.rotate.entry[2][1] };
			const RE::NiPoint3 d = cw.translate + forward * kArrowAimReach - origin;
			const float len = d.Length();
			if (len > 1.0f) {
				const float pitch = -std::asin(std::clamp(d.z / len, -1.0f, 1.0f));
				const float heading = std::atan2(d.x, d.y);
				float turn = std::fabs(heading - ownHeading);
				if (turn > 3.14159265f) {
					turn = 6.2831853f - turn;
				}
				if (turn < 0.5f && std::fabs(pitch - ownPitch) < 0.5f) {
					aim = { pitch, heading };
					aimFrom = "the crosshair";
				}
			}
		}
		RE::EnchantmentItem* enchant = weap->formEnchanting;
		for (const bool left : { false, true }) {
			const auto entry = player->GetEquippedEntryData(left);
			if (entry && entry->object == weap) {
				if (const auto own = entry->GetEnchantment()) {
					enchant = own;  // an enchantment the player put on the bow
				}
				break;
			}
		}
		const bool research = g_research.load(std::memory_order_relaxed);
		constexpr float DEG = 0.0174532925f;
		float lastSpeed = 0.0f;
		for (int i = 0; i < a_count; ++i) {
			const int step = i / 2 + 1;                          // 1, 1, 2, 2, ...
			const float side = (i % 2 == 0) ? 1.0f : -1.0f;      // right, left, right, left
			RE::Projectile::ProjectileRot angles{ aim.x, aim.z + side * step * a_spreadDeg * DEG };
			RE::Projectile::LaunchData data(player, origin, angles, ammo, weap);
			data.power = a_power;
			data.enchantItem = enchant;
			data.poison = nullptr;
			RE::ProjectileHandle handle;
			RE::Projectile::Launch(&handle, data);
			const auto arrow = handle.get();
			if (!arrow) {
				SKSE::log::info("Extra arrows: the game launched no arrow");
				continue;
			}
			auto& rt = arrow->GetProjectileRuntimeData();
			rt.flags.set(RE::Projectile::Flags::kDestroyAfterHit);  // can't be picked up
			// 0.24.7: the launch resets the draw to the weakest (the 0.24.6 log: asked 1.00, got 0.35, speed 756,
			// damage 5.1 against the real arrow's 14.7), most likely because the player's bow is already let go.
			// Put the real draw back, scale the damage with it, and bring any speed already given up to match.
			const float launchedPower = rt.power;
			const float launchedSpeed = arrow->GetSpeed();
			if (launchedPower > 0.0f && launchedPower != a_power) {
				rt.weaponDamage *= a_power / launchedPower;
			}
			rt.power = a_power;
			const float speed = arrow->GetSpeed();
			const float moving = rt.velocity.Length();
			if (moving > 1.0f && speed > 0.0f) {
				rt.velocity *= speed / moving;
			}
			lastSpeed = speed;
			if (research) {
				SKSE::log::info("Extra arrows: arrow {} from ({:.0f}, {:.0f}, {:.0f}), aim {:.3f} / {:.3f} (player {:.3f} / {:.3f}), draw {:.2f} -> {:.2f}, speed {:.0f} -> {:.0f}, moving {:.0f}, damage {:.1f}",
					i + 1, origin.x, origin.y, origin.z, angles.x, angles.z, ownPitch, ownHeading, launchedPower, rt.power, launchedSpeed, speed, moving, rt.weaponDamage);
				// and a frame later: how fast it really flies
				SKSE::GetTaskInterface()->AddTask([handle, n = i + 1]() {
					if (const auto later = handle.get()) {
						const auto& lrt = later->GetProjectileRuntimeData();
						SKSE::log::info("Extra arrows: arrow {} a frame later: moving {:.0f}, draw {:.2f}, speed {:.0f}", n, lrt.velocity.Length(), lrt.power, later->GetSpeed());
					}
				});
			}
		}
		if (research) {
			SKSE::log::info("Extra arrows: {} more {} from {} (draw {:.2f}, speed {:.0f}, {:.1f} degrees apart, firing point {}, aimed at {})", a_count,
				ammo->GetName(), weap->GetName(), a_power, lastSpeed, a_spreadDeg, fireNode ? fireNode->name.c_str() : "none", aimFrom);
		}
	}

	class BowShotSink final : public RE::BSTEventSink<RE::TESPlayerBowShotEvent>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::TESPlayerBowShotEvent* a_event, RE::BSTEventSource<RE::TESPlayerBowShotEvent>*) override
		{
			const int count = g_extraArrows.load(std::memory_order_relaxed);
			if (!a_event || count <= 0) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const float power = std::clamp(a_event->shotPower, 0.0f, 1.0f);
			const float spread = g_arrowSpread.load(std::memory_order_relaxed);
			const RE::FormID weapon = a_event->weapon;
			const RE::FormID ammo = a_event->ammo;
			SKSE::GetTaskInterface()->AddTask([count, spread, power, weapon, ammo]() { LaunchExtraArrows(count, spread, power, weapon, ammo); });
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	BowShotSink g_bowShotSink;

	void SetExtraArrows(RE::StaticFunctionTag*, std::int32_t a_count, float a_spreadDegrees)
	{
		g_extraArrows.store(std::clamp(a_count, 0, 8), std::memory_order_relaxed);
		g_arrowSpread.store(std::clamp(a_spreadDegrees, 0.0f, 30.0f), std::memory_order_relaxed);
		SKSE::log::info("Extra arrows per shot: {} ({} degrees apart)", a_count, a_spreadDegrees);
	}

	// ------------------------------------------------------------------ Stage 4 step 5 (0.24.9): magic to Magicka
	// Bending the world B Mastery (Rusted-1, 2026-12-08, in place of reflecting spells and the 20% absorb chance):
	// 80% of the Health that hostile magic takes from the player comes back as Magicka. The 25% magic resistance
	// that goes with it is a plain Resist Magic effect on the ability.
	// How: on the three effect kinds that damage Health (Value Modifier, Dual Value Modifier, Absorb), the
	// player's Health is read before and after the game's own Update and Start of the effect, so what comes
	// back is what was really lost (after resistances and difficulty). Counted: hostile or
	// harmful effects of spells, scrolls, staffs, enchantments, powers and shouts not cast by the player.
	// Not counted: poisons, potions, diseases, abilities.
	std::atomic<float> g_magicToMagicka{ 0.0f };  // the share (0.8 = 80%) of Health lost to magic that comes back
	std::mutex         g_magicLogLock;
	float              g_magicLostSum = 0.0f;     // research log: added up, written at most once a second
	float              g_magicBackSum = 0.0f;
	long long          g_magicLogMs = 0;

	bool IsHostileMagicFromOthers(RE::ActiveEffect* a_effect, RE::Actor* a_player)
	{
		const auto setting = a_effect->GetBaseObject();
		if (!setting || !(setting->IsHostile() || setting->IsDetrimental())) {
			return false;
		}
		const auto spell = a_effect->spell;
		if (!spell) {
			return false;
		}
		switch (spell->GetSpellType()) {
		case RE::MagicSystem::SpellType::kSpell:
		case RE::MagicSystem::SpellType::kPower:
		case RE::MagicSystem::SpellType::kLesserPower:
		case RE::MagicSystem::SpellType::kVoicePower:
		case RE::MagicSystem::SpellType::kEnchantment:
		case RE::MagicSystem::SpellType::kStaffEnchantment:
		case RE::MagicSystem::SpellType::kScroll:
			break;
		default:
			return false;  // poisons, potions, ingredients, diseases, abilities
		}
		const auto caster = a_effect->GetCasterActor();
		return caster.get() != a_player;  // the player's own spells don't count
	}

	// 0.24.11: the 0.24.10 test logged nothing: the game doesn't reach ModifyActorValue through the vtable, so
	// that hook never ran. Now the hooks sit one level up, on each effect's Update (slot 0x04, every frame,
	// how Flames and other lasting damage land) and Start (slot 0x14, how Firebolt and other instant damage
	// land), which the game always calls through the vtable. Health is read around the game's own call; any
	// drop on the player from hostile magic of someone else gives Magicka back.
	void GiveMagickaForMagic(RE::ActiveEffect* a_effect, float a_lost, float a_share, RE::PlayerCharacter* a_player)
	{
		const float back = a_lost * a_share;
		a_player->AsActorValueOwner()->RestoreActorValue(RE::ActorValue::kMagicka, back);
		if (g_research.load(std::memory_order_relaxed)) {
			std::unique_lock lock(g_magicLogLock);
			g_magicLostSum += a_lost;
			g_magicBackSum += back;
			const long long now = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
			if (now - g_magicLogMs >= 1000) {
				const auto caster = a_effect->GetCasterActor();
				SKSE::log::info("Magic to Magicka: lost {:.1f} Health to magic ({} from {}), {:.1f} Magicka back", g_magicLostSum,
					a_effect->spell ? a_effect->spell->GetName() : "?", caster ? caster->GetName() : "no one", g_magicBackSum);
				g_magicLostSum = 0.0f;
				g_magicBackSum = 0.0f;
				g_magicLogMs = now;
			}
		}
	}

	// true when this effect is hostile magic on the player from someone else, and the Mastery is on
	bool WatchMagicOnPlayer(RE::ActiveEffect* a_effect, RE::PlayerCharacter*& a_player, float& a_share)
	{
		a_share = g_magicToMagicka.load(std::memory_order_relaxed);
		if (a_share <= 0.0f || !a_effect) {
			return false;
		}
		a_player = RE::PlayerCharacter::GetSingleton();
		return a_player && a_effect->GetTargetActor() == a_player && IsHostileMagicFromOthers(a_effect, a_player);
	}

	template <int N>
	struct MagicEffectUpdate
	{
		static void thunk(RE::ActiveEffect* a_this, float a_delta)
		{
			RE::PlayerCharacter* player = nullptr;
			float share = 0.0f;
			if (!WatchMagicOnPlayer(a_this, player, share)) {
				func(a_this, a_delta);
				return;
			}
			const auto values = player->AsActorValueOwner();
			const float before = values->GetActorValue(RE::ActorValue::kHealth);
			func(a_this, a_delta);
			const float lost = before - values->GetActorValue(RE::ActorValue::kHealth);
			if (lost > 0.0f) {
				GiveMagickaForMagic(a_this, lost, share, player);
			}
		}
		static inline REL::Relocation<decltype(thunk)> func;
		static constexpr std::size_t idx = 0x04;  // ActiveEffect::Update
	};

	template <int N>
	struct MagicEffectStart
	{
		static void thunk(RE::ActiveEffect* a_this)
		{
			RE::PlayerCharacter* player = nullptr;
			float share = 0.0f;
			if (!WatchMagicOnPlayer(a_this, player, share)) {
				func(a_this);
				return;
			}
			const auto values = player->AsActorValueOwner();
			const float before = values->GetActorValue(RE::ActorValue::kHealth);
			func(a_this);
			const float lost = before - values->GetActorValue(RE::ActorValue::kHealth);
			if (g_research.load(std::memory_order_relaxed)) {
				const auto caster = a_this->GetCasterActor();
				SKSE::log::info("Magic to Magicka: {} of {} from {} landed on you ({:.1f} Health at the start)",
					a_this->GetBaseObject() ? a_this->GetBaseObject()->GetName() : "?", a_this->spell ? a_this->spell->GetName() : "?",
					caster ? caster->GetName() : "no one", lost);
			}
			if (lost > 0.0f) {
				GiveMagickaForMagic(a_this, lost, share, player);
			}
		}
		static inline REL::Relocation<decltype(thunk)> func;
		static constexpr std::size_t idx = 0x14;  // ActiveEffect::Start
	};

	void InstallMagicToMagickaHooks()
	{
		REL::Relocation<std::uintptr_t> plain{ RE::VTABLE_ValueModifierEffect[0] };
		REL::Relocation<std::uintptr_t> dual{ RE::VTABLE_DualValueModifierEffect[0] };
		REL::Relocation<std::uintptr_t> absorb{ RE::VTABLE_AbsorbEffect[0] };
		MagicEffectUpdate<0>::func = plain.write_vfunc(MagicEffectUpdate<0>::idx, MagicEffectUpdate<0>::thunk);
		MagicEffectUpdate<1>::func = dual.write_vfunc(MagicEffectUpdate<1>::idx, MagicEffectUpdate<1>::thunk);
		MagicEffectUpdate<2>::func = absorb.write_vfunc(MagicEffectUpdate<2>::idx, MagicEffectUpdate<2>::thunk);
		MagicEffectStart<0>::func = plain.write_vfunc(MagicEffectStart<0>::idx, MagicEffectStart<0>::thunk);
		MagicEffectStart<1>::func = dual.write_vfunc(MagicEffectStart<1>::idx, MagicEffectStart<1>::thunk);
		MagicEffectStart<2>::func = absorb.write_vfunc(MagicEffectStart<2>::idx, MagicEffectStart<2>::thunk);
		SKSE::log::info("Hooked Update (slot 0x04) and Start (slot 0x14) of the value-modifier, dual and absorb effects (magic to Magicka)");
	}

	void SetMagicToMagicka(RE::StaticFunctionTag*, float a_share)
	{
		const float share = std::clamp(a_share, 0.0f, 1.0f);
		g_magicToMagicka.store(share, std::memory_order_relaxed);
		SKSE::log::info("Magic damage back as Magicka: {:.0f}%", share * 100.0f);
	}

	bool RegisterPapyrus(RE::BSScript::IVirtualMachine* a_vm)
	{
		a_vm->RegisterFunction("SetCastSpeed"sv, "WAY_Native"sv, SetCastSpeed);
		a_vm->RegisterFunction("GetCastSpeed"sv, "WAY_Native"sv, GetCastSpeed);
		a_vm->RegisterFunction("SetSoulTrapBlocked"sv, "WAY_Native"sv, SetSoulTrapBlocked);
		a_vm->RegisterFunction("SoulTrapBlockWorks"sv, "WAY_Native"sv, SoulTrapBlockWorks);
		a_vm->RegisterFunction("SetBanditLootCut"sv, "WAY_Native"sv, SetBanditLootCut);
		a_vm->RegisterFunction("SetBanditLootBonus"sv, "WAY_Native"sv, SetBanditLootBonus);
		a_vm->RegisterFunction("SetSummonCastSpeed"sv, "WAY_Native"sv, SetSummonCastSpeed);
		a_vm->RegisterFunction("IsPlayerSummon"sv, "WAY_Native"sv, IsPlayerSummon);
		a_vm->RegisterFunction("GetPlayerSummons"sv, "WAY_Native"sv, GetPlayerSummons);
		a_vm->RegisterFunction("GetHostilesNear"sv, "WAY_Native"sv, GetHostilesNear);
		a_vm->RegisterFunction("SetArmyHaste"sv, "WAY_Native"sv, SetArmyHaste);
		a_vm->RegisterFunction("ArmyStatus"sv, "WAY_Native"sv, ArmyStatus);          // 0.22.1
		a_vm->RegisterFunction("PickFoe"sv, "WAY_Native"sv, PickFoe);
		a_vm->RegisterFunction("SwarmOrders"sv, "WAY_Native"sv, SwarmOrders);
		a_vm->RegisterFunction("NearestHostile"sv, "WAY_Native"sv, NearestHostile);  // 0.23.0
		a_vm->RegisterFunction("SetNoCollision"sv, "WAY_Native"sv, SetNoCollision);
		a_vm->RegisterFunction("Log"sv, "WAY_Native"sv, Log);
		a_vm->RegisterFunction("SetCastSlow"sv, "WAY_Native"sv, SetCastSlow);
		a_vm->RegisterFunction("SetCraftWatch"sv, "WAY_Native"sv, SetCraftWatch);
		a_vm->RegisterFunction("SetHarvestLoss"sv, "WAY_Native"sv, SetHarvestLoss);
		a_vm->RegisterFunction("SetSchoolCastSpeed"sv, "WAY_Native"sv, SetSchoolCastSpeed);
		a_vm->RegisterFunction("SetHarvestDouble"sv, "WAY_Native"sv, SetHarvestDouble);
		a_vm->RegisterFunction("SetHarvestMore"sv, "WAY_Native"sv, SetHarvestMore);
		a_vm->RegisterFunction("GetAlliesNear"sv, "WAY_Native"sv, GetAlliesNear);
		a_vm->RegisterFunction("CastPotion"sv, "WAY_Native"sv, CastPotion);
		a_vm->RegisterFunction("GetPlayerPoisonOn"sv, "WAY_Native"sv, GetPlayerPoisonOn);
		a_vm->RegisterFunction("SetAttackSpeed"sv, "WAY_Native"sv, SetAttackSpeed);
		a_vm->RegisterFunction("SetUndeadAttackSlow"sv, "WAY_Native"sv, SetUndeadAttackSlow);
		a_vm->RegisterFunction("SetFoeNear"sv, "WAY_Native"sv, SetFoeNear);
		a_vm->RegisterFunction("SetAttackSpeedOn"sv, "WAY_Native"sv, SetAttackSpeedOn);
		a_vm->RegisterFunction("IsAttackSpeedOn"sv, "WAY_Native"sv, IsAttackSpeedOn);
		a_vm->RegisterFunction("GetAttackSpeedInfo"sv, "WAY_Native"sv, GetAttackSpeedInfo);
		a_vm->RegisterFunction("SetKeywordCastSpeed"sv, "WAY_Native"sv, SetKeywordCastSpeed);
		a_vm->RegisterFunction("SetWeaponHandCastSpeed"sv, "WAY_Native"sv, SetWeaponHandCastSpeed);
		a_vm->RegisterFunction("GetPerkSpellDuration"sv, "WAY_Native"sv, GetPerkSpellDuration);
		a_vm->RegisterFunction("ApplyPerkReanimateSpell"sv, "WAY_Native"sv, ApplyPerkReanimateSpell);
		a_vm->RegisterFunction("GetActorsNear"sv, "WAY_Native"sv, GetActorsNear);
		a_vm->RegisterFunction("SetLockBreakOpen"sv, "WAY_Native"sv, SetLockBreakOpen);  // 0.24.0
		a_vm->RegisterFunction("SetResearchLog"sv, "WAY_Native"sv, SetResearchLog);
		a_vm->RegisterFunction("ResearchLogOn"sv, "WAY_Native"sv, ResearchLogOn);
		compat::RegisterPapyrus(a_vm);  // 0.37.0: CompatSummary, PeopleRace
		a_vm->RegisterFunction("MagelightFoes"sv, "WAY_Native"sv, MagelightFoes);
		a_vm->RegisterFunction("StretchBreath"sv, "WAY_Native"sv, StretchBreath);
		a_vm->RegisterFunction("SetExtraArrows"sv, "WAY_Native"sv, SetExtraArrows);  // 0.24.2
		a_vm->RegisterFunction("SetMagicToMagicka"sv, "WAY_Native"sv, SetMagicToMagicka);  // 0.24.9
		a_vm->RegisterFunction("SetAlchemyBonuses"sv, "WAY_Native"sv, SetAlchemyBonuses);  // 0.24.13
		a_vm->RegisterFunction("SetVenomBoost"sv, "WAY_Native"sv, SetVenomBoost);  // 0.29.0
		a_vm->RegisterFunction("SetCombatBonuses"sv, "WAY_Native"sv, SetCombatBonuses);  // 0.24.14
		a_vm->RegisterFunction("SetPockets"sv, "WAY_Native"sv, SetPockets);  // 0.24.18
		a_vm->RegisterFunction("SetSmithing"sv, "WAY_Native"sv, SetSmithing);  // 0.25.0
		a_vm->RegisterFunction("PlayerReallyOver"sv, "WAY_Native"sv, PlayerReallyOver);  // 0.24.18
		return true;
	}

	// ------------------------------------------------------------------ save loads / new game
	void OnMessage(SKSE::MessagingInterface::Message* a_msg)
	{
		switch (a_msg->type) {
		case SKSE::MessagingInterface::kPreLoadGame:
		case SKSE::MessagingInterface::kNewGame:
			g_percent.store(0.0f, std::memory_order_relaxed);  // the save's own script sends its numbers
			g_blockSoulTrap.store(false, std::memory_order_relaxed);
			g_lootCut.store(0.0f, std::memory_order_relaxed);
			g_lootBonus.store(0.0f, std::memory_order_relaxed);
			g_summonPercent.store(0.0f, std::memory_order_relaxed);
			g_castSlow.store(1.0f, std::memory_order_relaxed);
			g_watchForge.store(false, std::memory_order_relaxed);
			g_watchAlchemy.store(false, std::memory_order_relaxed);
			g_harvestLoss.store(0.0f, std::memory_order_relaxed);
			g_harvestDouble.store(0.0f, std::memory_order_relaxed);
			for (auto& m : g_harvestMore) {
				m.store(0.0f, std::memory_order_relaxed);
			}
			for (auto& p : g_schoolPercent) {
				p.store(0.0f, std::memory_order_relaxed);
			}
			for (auto& a : g_attack) {  // 0.16.0
				a.store(0.0f, std::memory_order_relaxed);
			}
			for (std::size_t i = 0; i < 2; ++i) {
				g_slowPct[i].store(0.0f, std::memory_order_relaxed);
				g_slowMeters[i].store(0.0f, std::memory_order_relaxed);
			}
			for (std::size_t i = 0; i < CAST_KEYWORDS; ++i) {
				g_castKwPct[i].store(0.0f, std::memory_order_relaxed);
				g_dualKwPct[i].store(0.0f, std::memory_order_relaxed);
			}
			g_weaponHandCast.store(0.0f, std::memory_order_relaxed);
			g_undeadNear.store(false, std::memory_order_relaxed);
			g_vampireNear.store(false, std::memory_order_relaxed);
			g_attackOn.store(true, std::memory_order_relaxed);
			g_hastePct.store(0.0f, std::memory_order_relaxed);  // 0.22.0: WAY_Army sends it again on its next tick
			g_lockBreakOpen.store(0.0f, std::memory_order_relaxed);  // 0.24.0: WAY_ChainAuras sends it again
			g_research.store(false, std::memory_order_relaxed);      // WAY_ChainAuras sends the switch again
			g_breathLast = -1.0f;
			g_extraArrows.store(0, std::memory_order_relaxed);  // 0.24.2: WAY_PlayerAlias sends it again
			g_magicToMagicka.store(0.0f, std::memory_order_relaxed);  // 0.24.9: WAY_PlayerAlias sends it again
			g_potionLonger.store(0.0f, std::memory_order_relaxed);  // 0.24.13: WAY_PlayerAlias sends these again
			g_poisonLonger.store(0.0f, std::memory_order_relaxed);
			g_venomBoost.store(1.0f, std::memory_order_relaxed);  // 0.29.0: WAY_PlayerAlias sends it again
			g_ingredientKeep.store(0.0f, std::memory_order_relaxed);
			g_lockHitOpen.store(0.0f, std::memory_order_relaxed);  // 0.24.14: WAY_PlayerAlias sends these again
			g_raisedSkeletons.store(0.0f, std::memory_order_relaxed);
			g_weightRules.store(0, std::memory_order_relaxed);  // 0.24.18: WAY_PlayerAlias sends these again
			g_smithImproveRefund.store(0.0f, std::memory_order_relaxed);  // 0.25.0: and these (the recipes stay as they
			g_smithMakeRefund.store(0.0f, std::memory_order_relaxed);     // are until SetSmithing says otherwise)
			g_smithMadeLevel.store(0, std::memory_order_relaxed);
			g_overMode.store(0, std::memory_order_relaxed);
			g_illusionArea.store(0.0f, std::memory_order_relaxed);
			ApplyIllusionArea();  // the records back to their own areas until the save says otherwise
			{
				std::unique_lock lock(g_ingrLock);
				g_ingrBefore.clear();
				g_ingrNoted = false;
			}
			{
				std::unique_lock lock(g_hasteLock);
				g_hasteCenter = RE::ActorHandle();
			}
			break;
		case SKSE::MessagingInterface::kDataLoaded:
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESActivateEvent>(&g_activateSink);
			SKSE::log::info("Watching activations (bandit-camp containers)");
			if (const auto crafted = RE::ItemCrafted::GetEventSource()) {
				crafted->AddEventSink(&g_craftSink);
			}
			if (const auto harvested = RE::TESHarvestedEvent::GetEventSource()) {
				harvested->AddEventSink(&g_harvestSink);
			}
			SKSE::log::info("Watching crafting and harvesting (injuries)");
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESContainerChangedEvent>(&g_containerSink);
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESEquipEvent>(&g_equipSink);  // 0.24.18: worn armor
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESHitEvent>(&g_hitSink);
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESPlayerBowShotEvent>(&g_bowShotSink);  // 0.24.6: extra arrows
			if (const auto ui = RE::UI::GetSingleton()) {
				ui->AddEventSink<RE::MenuOpenCloseEvent>(&g_craftingMenuSink);  // 0.24.13: ingredients kept
			}
			SKSE::log::info("Watching the pack (lockpicks) and hits on things (research)");
			g_undeadKeyword.store(RE::TESForm::LookupByID<RE::BGSKeyword>(0x00013796));  // ActorTypeUndead
			compat::Apply();  // 0.37.0 (Stage 9): the kind keywords for DLC and other mods' races and magic
			break;
		default:
			break;
		}
	}
}

SKSEPluginLoad(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse, { .trampoline = true, .trampolineSize = 256 });
	SKSE::log::info("Who Are You? plugin {} loading, game {}", "0.37.0", REL::Module::get().version().string());

	InstallHook();
	InstallSoulTrapHook();
	InstallAttackSpeedHook();
	InstallStep5Hooks();
	InstallMagicToMagickaHooks();
	if (!SKSE::GetPapyrusInterface()->Register(RegisterPapyrus)) {
		SKSE::log::error("Could not register WAY_Native functions");
	}
	const auto save = SKSE::GetSerializationInterface();
	save->SetUniqueID(SAVE_ID);
	save->SetSaveCallback(OnSave);
	save->SetLoadCallback(OnLoad);
	save->SetRevertCallback(OnRevert);
	if (!SKSE::GetMessagingInterface()->RegisterListener(OnMessage)) {
		SKSE::log::error("Could not listen for save loads");
	}
	SKSE::log::info("Loaded");
	return true;
}
