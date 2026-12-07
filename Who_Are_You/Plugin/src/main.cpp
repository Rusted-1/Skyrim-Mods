// Who Are You? - SKSE plugin: the player's casting-speed bonus (Hagraven 5%, Inspired by a Wizard 2%),
// the soul-trap block of the fear Kidnapped by necromancers (0.7.1), and the bandit-camp chest cut of
// the fear The bandit raid (0.7.2), and parts of the Conquered perks (0.8.0): more gold and gems in
// bandit-camp chests, faster undead summoning, and telling Papyrus which actors are the player's summons.
// Good moments (0.10.0): casting speed per magic school (The ice cream prank) and double harvests
// (The ingredient hunter).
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

#include <array>
#include <atomic>
#include <mutex>
#include <random>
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

	// ------------------------------------------------------------------ the hook
	struct SetCastingTimerForCharge
	{
		static void thunk(RE::ActorMagicCaster* a_caster)
		{
			func(a_caster);  // Skyrim sets castingTimer first

			const float general = g_percent.load(std::memory_order_relaxed);
			const float summon = g_summonPercent.load(std::memory_order_relaxed);
			const float slow = g_castSlow.load(std::memory_order_relaxed);
			if ((general <= 0.0f && summon <= 0.0f && slow == 1.0f && !AnySchoolPercent()) || !a_caster) {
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
			if (summon > 0.0f && HasEffectKeyword(spell, g_summonKeyword.load(std::memory_order_relaxed))) {
				speed *= 1.0f + summon / 100.0f;
			}
			speed *= 1.0f + SchoolPercent(spell) / 100.0f;  // e.g. The ice cream prank: Illusion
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
			break;
		default:
			break;
		}
	}
}

SKSEPluginLoad(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse, { .trampoline = true, .trampolineSize = 14 });
	SKSE::log::info("Who Are You? plugin {} loading, game {}", "0.15.2", REL::Module::get().version().string());

	InstallHook();
	InstallSoulTrapHook();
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
