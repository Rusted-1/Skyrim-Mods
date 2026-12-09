// Smithing Tracer - a test tool made while building Who Are You? (it is NOT part of the mod).
// It only watches and writes Documents\My Games\Skyrim Special Edition\SKSE\SmithingTracer.log:
// - at start-up: which DLL owns each piece of game code the improve screen uses (a mod that hooked it shows up);
// - while the Crafting Menu is open: the bench, every item the improve screen lists and the recipe the game found
//   for it, every button press and Scaleform call, the screen's texts, and any notification;
// - for the selected item: every improve recipe in the game for it, whether it fits this bench, and each of its
//   conditions one by one.
// Every hook calls the game's (or the other mod's) code and returns its answer unchanged.
// SPDX-License-Identifier: GPL-3.0-or-later

#include <intrin.h>

namespace
{
	using namespace std::literals;

	// ------------------------------------------------------------------ who owns an address
	std::string ModuleName(std::uintptr_t a_address, std::uintptr_t* a_offset = nullptr)
	{
		HMODULE module = nullptr;
		if (!a_address || !GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
							  reinterpret_cast<LPCWSTR>(a_address), &module) ||
			!module) {
			return {};
		}
		wchar_t path[MAX_PATH]{};
		GetModuleFileNameW(module, path, MAX_PATH);
		std::wstring full(path);
		const auto slash = full.find_last_of(L"\\/");
		std::string name;
		for (wchar_t c : (slash == std::wstring::npos ? full : full.substr(slash + 1))) {
			name += c < 128 ? static_cast<char>(c) : '?';
		}
		if (a_offset) {
			*a_offset = a_address - reinterpret_cast<std::uintptr_t>(module);
		}
		return name;
	}

	std::string Where(std::uintptr_t a_address)
	{
		std::uintptr_t offset = 0;
		const auto name = ModuleName(a_address, &offset);
		return name.empty() ? std::format("{:X} (memory no DLL owns: a hook library's own code)", a_address) :
		                      std::format("{}+{:X}", name, offset);
	}

	// Where a function really goes: follows jumps that hook libraries put at a function's start.
	std::string Follow(std::uintptr_t a_address)
	{
		std::string out = Where(a_address);
		auto at = a_address;
		for (int hop = 0; hop < 4 && at; ++hop) {
			const auto b = reinterpret_cast<const std::uint8_t*>(at);
			std::uintptr_t next = 0;
			if (b[0] == 0xE9) {
				next = at + 5 + *reinterpret_cast<const std::int32_t*>(b + 1);
			} else if (b[0] == 0xFF && b[1] == 0x25) {
				next = *reinterpret_cast<const std::uintptr_t*>(at + 6 + *reinterpret_cast<const std::int32_t*>(b + 2));
			} else {
				break;
			}
			out += " -> jumps to " + Where(next);
			at = next;
		}
		return out;
	}

	bool NotTheGame(const std::string& a_where)
	{
		return !a_where.starts_with("SkyrimSE.exe") || a_where.find("jumps to") != std::string::npos;
	}

	void LogOwner(const std::string& a_what, std::uintptr_t a_address)
	{
		const auto where = Follow(a_address);
		SKSE::log::info("  {:<52} {}{}", a_what, where, NotTheGame(where) ? "   <-- CHANGED BY A MOD" : "");
	}

	void LogVtable(const char* a_name, const REL::VariantID& a_vtable, std::size_t a_slots)
	{
		const auto vtbl = reinterpret_cast<const std::uintptr_t*>(a_vtable.address());
		for (std::size_t i = 0; i < a_slots; ++i) {
			LogOwner(std::format("{} slot {}", a_name, i), vtbl[i]);
		}
	}

	// ------------------------------------------------------------------ forms and values as text
	std::string FileOf(const RE::TESForm* a_form, std::int32_t a_index)
	{
		const auto file = a_form ? a_form->GetFile(a_index) : nullptr;
		return file ? std::string(file->GetFilename()) : "?"s;
	}

	// 0.1.1: checks before touching anything. 0.1.0 crashed because the improve list holds each item one step
	// further away than the library says (an inventory entry, not the item), so every pointer is checked first.
	bool Readable(const void* a_address, std::size_t a_size)
	{
		MEMORY_BASIC_INFORMATION info{};
		if (!a_address || reinterpret_cast<std::uintptr_t>(a_address) < 0x10000 ||
			!VirtualQuery(a_address, &info, sizeof(info)) || info.State != MEM_COMMIT ||
			(info.Protect & (PAGE_NOACCESS | PAGE_GUARD)) ||
			!(info.Protect & (PAGE_READONLY | PAGE_READWRITE | PAGE_WRITECOPY | PAGE_EXECUTE_READ | PAGE_EXECUTE_READWRITE))) {
			return false;
		}
		return reinterpret_cast<std::uintptr_t>(a_address) + a_size <=
		       reinterpret_cast<std::uintptr_t>(info.BaseAddress) + info.RegionSize;
	}

	bool IsGameObject(const void* a_address)  // its first 8 bytes point at a vtable inside SkyrimSE.exe
	{
		if (!Readable(a_address, 0x20)) {
			return false;
		}
		const auto vtbl = *reinterpret_cast<const std::uintptr_t*>(a_address);
		const auto rdata = REL::Module::get().segment(REL::Segment::rdata);
		return vtbl >= rdata.address() && vtbl < rdata.address() + rdata.size();  // vtables live in .rdata
	}

	// A form, if the pointer is one (checked), else nullptr.
	const RE::TESForm* AsForm(const void* a_address)
	{
		if (!IsGameObject(a_address)) {
			return nullptr;
		}
		const auto form = static_cast<const RE::TESForm*>(a_address);
		const auto type = static_cast<std::uint32_t>(form->GetFormType());
		return type > 0 && type < static_cast<std::uint32_t>(RE::FormType::Max) ? form : nullptr;
	}

	// An entry's "item": the form itself, or an inventory entry whose first 8 bytes are the item.
	const RE::TESForm* EntryItem(const void* a_address, bool* a_wasInventoryEntry = nullptr)
	{
		if (const auto form = AsForm(a_address)) {
			return form;
		}
		if (Readable(a_address, 8)) {
			if (const auto form = AsForm(*reinterpret_cast<void* const*>(a_address))) {
				if (a_wasInventoryEntry) {
					*a_wasInventoryEntry = true;
				}
				return form;
			}
		}
		return nullptr;
	}

	std::string FormText(const RE::TESForm* a_form)
	{
		if (!a_form) {
			return "none";
		}
		if (!AsForm(a_form)) {
			return std::format("[not a form: {:X}]", reinterpret_cast<std::uintptr_t>(a_form));
		}
		std::string name = a_form->GetName() ? a_form->GetName() : "";
		std::string edid = a_form->GetFormEditorID() ? a_form->GetFormEditorID() : "";
		auto text = std::format("\"{}\" {:08X}", name, a_form->GetFormID());
		if (!edid.empty()) {
			text += " " + edid;
		}
		const auto first = FileOf(a_form, 0);
		const auto last = FileOf(a_form, -1);
		text += first == last ? std::format(" (from {})", first) : std::format(" (from {}, last changed by {})", first, last);
		return text;
	}

	std::string ValueText(const RE::GFxValue& a_value)
	{
		using T = RE::GFxValue::ValueType;
		switch (a_value.GetType()) {
		case T::kUndefined:
			return "undefined";
		case T::kNull:
			return "null";
		case T::kBoolean:
			return a_value.GetBool() ? "true" : "false";
		case T::kNumber:
			return std::format("{}", a_value.GetNumber());
		case T::kString:
			return std::format("\"{}\"", a_value.GetString() ? a_value.GetString() : "");
		case T::kArray:
			return std::format("[array of {}]", a_value.GetArraySize());
		default:
			return "[object]";
		}
	}

	std::string TextOf(const RE::GFxValue& a_field)
	{
		if (!a_field.IsObject() && !a_field.IsDisplayObject()) {
			return {};
		}
		RE::GFxValue text;
		for (const char* member : { "text", "htmlText" }) {
			if (a_field.GetMember(member, &text) && text.IsString() && text.GetString() && *text.GetString()) {
				return text.GetString();
			}
		}
		return {};
	}

	std::string BenchKeywords(const RE::TESFurniture* a_bench)
	{
		std::string out;
		for (std::uint32_t i = 0; a_bench && i < a_bench->numKeywords; ++i) {
			const auto kw = a_bench->keywords[i];
			out += kw ? std::format("{}{} {:08X}", out.empty() ? "" : ", ", kw->GetFormEditorID(), kw->GetFormID()) : "";
		}
		return out.empty() ? "none" : out;
	}

	bool BenchHas(const RE::TESFurniture* a_bench, const RE::BGSKeyword* a_keyword)
	{
		for (std::uint32_t i = 0; a_bench && a_keyword && i < a_bench->numKeywords; ++i) {
			if (a_bench->keywords[i] == a_keyword) {
				return true;
			}
		}
		return false;
	}

	// ------------------------------------------------------------------ the improve screen
	RE::CraftingSubMenus::SmithingMenu* OpenSmithingMenu()
	{
		const auto ui = RE::UI::GetSingleton();
		const auto menu = ui ? ui->GetMenu<RE::CraftingMenu>() : RE::GPtr<RE::CraftingMenu>{};
		const auto sub = menu ? menu->GetCraftingSubMenu() : nullptr;
		if (!sub) {
			return nullptr;
		}
		const auto vtbl = *reinterpret_cast<const std::uintptr_t*>(sub);
		return vtbl == RE::VTABLE_CraftingSubMenus__SmithingMenu[0].address() ?
		           static_cast<RE::CraftingSubMenus::SmithingMenu*>(sub) :
		           nullptr;
	}

	bool CraftingOpen()
	{
		const auto ui = RE::UI::GetSingleton();
		return ui && ui->IsMenuOpen(RE::CraftingMenu::MENU_NAME);
	}

	void LogConditions(const RE::TESCondition& a_conditions)
	{
		const auto player = RE::PlayerCharacter::GetSingleton();
		int n = 0;
		for (auto item = a_conditions.head; item; item = item->next, ++n) {
			const auto& d = item->data;
			const auto fn = static_cast<std::uint16_t>(d.functionData.function.get());
			// 659 / 660 (EPTemperingItemIsEnchanted / HasKeyword) read the item the menu is working on; outside the
			// game's own check they may not be safe, so they are only shown.
			const bool skip = fn == 659 || fn == 660;
			RE::ConditionCheckParams params(player, player);
			const bool result = skip ? false : item->IsTrue(params);
			const auto param = static_cast<RE::TESForm*>(d.functionData.params[0]);
			const bool isForm = param && reinterpret_cast<std::uintptr_t>(param) > 0x10000;
			const float value = d.flags.global ? (d.comparisonValue.g ? d.comparisonValue.g->value : 0.0f) : d.comparisonValue.f;
			static constexpr const char* OPS[] = { "==", "!=", ">", ">=", "<", "<=", "?", "?" };
			SKSE::log::info("        condition {}: function {}{} {} {}{} -> {}{}", n, fn,
				fn == 659 ? " (EPTemperingItemIsEnchanted)" : fn == 660 ? " (EPTemperingItemHasKeyword)" : fn == 448 ? " (HasPerk)" : "",
				OPS[static_cast<int>(d.flags.opCode) & 7], value, isForm ? " with " + FormText(param) : "",
				skip ? "(only the game can check this one)" : (result ? "TRUE" : "false"), d.flags.isOR ? "  [OR]" : "");
		}
		if (n == 0) {
			SKSE::log::info("        no conditions");
		}
	}

	// Every improve/craft recipe in the game for an item, and how it fits this bench.
	void LogRecipesFor(const RE::TESForm* a_item, const RE::TESFurniture* a_bench)
	{
		const auto data = RE::TESDataHandler::GetSingleton();
		if (!data || !a_item) {
			return;
		}
		int found = 0;
		for (const auto cobj : data->GetFormArray<RE::BGSConstructibleObject>()) {
			if (!cobj || cobj->createdItem != a_item) {
				continue;
			}
			++found;
			const bool fits = BenchHas(a_bench, cobj->benchKeyword);
			SKSE::log::info("      recipe {} for bench {} - this bench {}", FormText(cobj), FormText(cobj->benchKeyword),
				fits ? "HAS that keyword" : "does NOT have that keyword");
			if (fits) {
				LogConditions(cobj->conditions);
			}
		}
		if (!found) {
			SKSE::log::info("      no recipe in the game makes or improves this item");
		}
	}

	void LogEntry(const char* a_label, const RE::CraftingSubMenus::SmithingMenu::SmithingItemEntry& a_entry)
	{
		bool inventoryEntry = false;
		const auto item = EntryItem(a_entry.item, &inventoryEntry);
		const auto recipe = AsForm(a_entry.constructibleObject);
		std::string raw;
		const auto words = reinterpret_cast<const std::uint64_t*>(&a_entry);
		for (int i = 0; i < 6; ++i) {
			raw += std::format("{}{:X}", i ? " " : "", words[i]);
		}
		SKSE::log::info("    {}: {}{} | recipe the game picked: {} | raw {}", a_label,
			item ? FormText(item) : std::format("[unreadable {:X}]", reinterpret_cast<std::uintptr_t>(a_entry.item)),
			inventoryEntry ? " (held in an inventory entry)" : "",
			recipe ? FormText(recipe) : (a_entry.constructibleObject ? std::format("[not a form: {:X}]", reinterpret_cast<std::uintptr_t>(a_entry.constructibleObject)) : "none"s),
			raw);
	}

	void DumpState(const std::string& a_when, bool a_wholeList)
	{
		const auto menu = OpenSmithingMenu();
		if (!menu) {
			return;
		}
		const auto bench = menu->furniture;
		SKSE::log::info("  [{}] improve screen: bench {} (type {}, skill {}), keywords: {}; furniture ref {}; {} items; "
						"current {}, selected {}, type {}",
			a_when, FormText(bench), bench ? static_cast<int>(bench->workBenchData.benchType.underlying()) : -1,
			bench ? static_cast<int>(bench->workBenchData.usesSkill.underlying()) : -1, BenchKeywords(bench),
			menu->furnitureRef ? FormText(menu->furnitureRef.get()) : "none", menu->recipes.size(), menu->currentIndex,
			menu->selectedIndex, static_cast<int>(menu->smithingType));
		for (const auto& [label, field] : { std::pair{ "menu name", &menu->menuName }, std::pair{ "item info", &menu->itemInfo },
				 std::pair{ "extra text", &menu->additionalDescription }, std::pair{ "button", &menu->buttonText },
				 std::pair{ "bottom bar", &menu->bottomBarInfo } }) {
			const auto text = TextOf(*field);
			if (!text.empty()) {
				SKSE::log::info("    screen text ({}): {}", label, text);
			}
		}
		if (a_wholeList) {
			int noRecipe = 0;
			for (std::uint32_t i = 0; i < menu->recipes.size(); ++i) {
				LogEntry(std::format("item {}", i).c_str(), menu->recipes[i]);
				noRecipe += menu->recipes[i].constructibleObject ? 0 : 1;
			}
			SKSE::log::info("    {} of {} listed items have no recipe the game picked", noRecipe, menu->recipes.size());
		}
		if (menu->currentIndex < menu->recipes.size()) {
			const auto& entry = menu->recipes[menu->currentIndex];
			LogEntry("SELECTED", entry);
			LogRecipesFor(EntryItem(entry.item), bench);
		}
	}

	// ------------------------------------------------------------------ hooks (all of them only watch)
	struct FxCallback  // FxDelegate::Callback: every call the menu's Flash file makes to the game
	{
		static void thunk(RE::FxDelegate* a_this, RE::GFxMovieView* a_view, const char* a_method, const RE::GFxValue* a_args,
			std::uint32_t a_count)
		{
			const std::string_view method = a_method ? a_method : "";
			const bool watch = CraftingOpen() && OpenSmithingMenu();
			const bool closing = method.find("Close") != std::string_view::npos || method.find("Exit") != std::string_view::npos;
			if (watch) {
				std::string args;
				for (std::uint32_t i = 0; i < a_count && i < 8; ++i) {
					args += (i ? ", " : "") + ValueText(a_args[i]);
				}
				SKSE::log::info("Flash -> game: {}({})", a_method ? a_method : "?", args);
			}
			func(a_this, a_view, a_method, a_args, a_count);
			if (watch && !closing) {  // the screen may be on its way out
				DumpState(std::format("after {}", a_method ? a_method : "?"), false);
			}
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	struct LoggingProcessor final : RE::FxDelegateHandler::CallbackProcessor
	{
		RE::FxDelegateHandler::CallbackProcessor* real{ nullptr };
		void Process(const RE::GString& a_name, RE::FxDelegateHandler::CallbackFn* a_fn) override
		{
			const auto where = Follow(reinterpret_cast<std::uintptr_t>(a_fn));
			SKSE::log::info("  improve screen answers Flash call {:<24} with {}{}", a_name.c_str(), where,
				NotTheGame(where) ? "   <-- CHANGED BY A MOD" : "");
			if (real) {
				real->Process(a_name, a_fn);
			}
		}
	};

	struct SmithingAccept  // registers the improve screen's answers to its Flash calls
	{
		static void thunk(RE::CraftingSubMenus::SmithingMenu* a_this, RE::FxDelegateHandler::CallbackProcessor* a_reg)
		{
			LoggingProcessor logger;
			logger.real = a_reg;
			func(a_this, a_reg ? &logger : a_reg);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	struct SmithingList  // builds the list of items to improve and picks each one's recipe
	{
		static void thunk(RE::CraftingSubMenus::SmithingMenu* a_this)
		{
			func(a_this);
			DumpState("list built", true);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	struct SmithingInput  // button presses on the improve screen
	{
		static bool thunk(RE::CraftingSubMenus::SmithingMenu* a_this, RE::BSFixedString* a_control)
		{
			const bool result = func(a_this, a_control);
			SKSE::log::info("Button: {} -> handled {}", a_control && a_control->c_str() ? a_control->c_str() : "?", result);
			DumpState("after the button", false);
			return result;
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	struct SmithingConfirm  // the "improve this?" box
	{
		static void thunk(RE::CraftingSubMenus::SmithingMenu::SmithingConfirmCallback* a_this, std::uint8_t a_button)
		{
			SKSE::log::info("Confirm box: button {}", a_button);
			func(a_this, a_button);
			DumpState("after the confirm box", false);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// A notification at the top left (the game's "You lack..." messages may come this way)
	std::size_t PrologueLength(const std::uint8_t* a_code, std::size_t a_need)
	{
		std::size_t n = 0;
		while (n < a_need) {
			const auto* b = a_code + n;
			if (b[0] >= 0x50 && b[0] <= 0x57) {
				n += 1;
			} else if ((b[0] == 0x40 || b[0] == 0x41) && b[1] >= 0x50 && b[1] <= 0x57) {
				n += 2;
			} else if ((b[0] == 0x48 || b[0] == 0x4C) && b[1] == 0x8B && (b[2] == 0xC4 || b[2] == 0xDC || b[2] == 0xEC)) {
				n += 3;
			} else if (b[0] == 0x48 && b[1] == 0x83 && b[2] == 0xEC) {
				n += 4;
			} else if (b[0] == 0x48 && b[1] == 0x81 && b[2] == 0xEC) {
				n += 7;
			} else if ((b[0] == 0x48 || b[0] == 0x4C) && b[1] == 0x89 && (b[2] & 0xC0) == 0x40 && (b[2] & 0x07) == 0x04 &&
					   b[3] == 0x24) {
				n += 5;
			} else if ((b[0] == 0x48 || b[0] == 0x4C) && b[1] == 0x89 && (b[2] & 0xC0) == 0x40 && (b[2] & 0x07) != 0x04) {
				n += 4;
			} else {
				return 0;
			}
		}
		return n;
	}

	struct Notification
	{
		static void thunk(const char* a_text, const char* a_sound, bool a_cancelIfQueued)
		{
			if (CraftingOpen()) {
				SKSE::log::info("Notification: \"{}\" (asked for by {})", a_text ? a_text : "",
					Where(reinterpret_cast<std::uintptr_t>(_ReturnAddress())));
			}
			func(a_text, a_sound, a_cancelIfQueued);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	void HookNotification()
	{
		const auto address = REL::RelocationID(52050, 52933).address();
		const auto b = reinterpret_cast<const std::uint8_t*>(address);
		const std::size_t n = PrologueLength(b, 5);
		if (n == 0 || b[0] == 0xE9 || b[0] == 0xFF) {
			SKSE::log::info("Notifications: not watched (the function starts in a way this tool doesn't copy)");
			return;
		}
		auto& trampoline = SKSE::GetTrampoline();
		auto stub = static_cast<std::uint8_t*>(trampoline.allocate(n + 14));
		std::memcpy(stub, b, n);
		stub[n] = 0xFF;
		stub[n + 1] = 0x25;
		*reinterpret_cast<std::int32_t*>(stub + n + 2) = 0;
		*reinterpret_cast<std::uintptr_t*>(stub + n + 6) = address + n;
		Notification::func = reinterpret_cast<std::uintptr_t>(stub);
		trampoline.write_branch<5>(address, &Notification::thunk);
		for (std::size_t i = 5; i < n; ++i) {
			REL::safe_write(address + i, std::uint8_t{ 0x90 });
		}
		SKSE::log::info("Notifications: watched");
	}

	// ------------------------------------------------------------------ menu open / close
	class MenuSink final : public RE::BSTEventSink<RE::MenuOpenCloseEvent>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::MenuOpenCloseEvent* a_event, RE::BSTEventSource<RE::MenuOpenCloseEvent>*) override
		{
			if (!a_event || a_event->menuName != RE::CraftingMenu::MENU_NAME) {
				return RE::BSEventNotifyControl::kContinue;
			}
			if (!a_event->opening) {
				SKSE::log::info("==== Crafting Menu closed");
				return RE::BSEventNotifyControl::kContinue;
			}
			const auto player = RE::PlayerCharacter::GetSingleton();
			const auto arcane = RE::TESForm::LookupByID<RE::BGSPerk>(0x0005218E);
			SKSE::log::info("==== Crafting Menu opened. Smithing {:.0f}; Arcane Blacksmith {}", player ?
				player->AsActorValueOwner()->GetActorValue(RE::ActorValue::kSmithing) : -1.0f,
				player && arcane && player->HasPerk(arcane) ? "yes" : "no");
			SKSE::GetTaskInterface()->AddUITask([] {
				const auto ui = RE::UI::GetSingleton();
				const auto menu = ui ? ui->GetMenu<RE::CraftingMenu>() : RE::GPtr<RE::CraftingMenu>{};
				if (!menu) {
					return;
				}
				const auto def = menu->uiMovie ? menu->uiMovie->GetMovieDef() : nullptr;
				SKSE::log::info("  Flash file: {}", def && def->GetFileURL() ? def->GetFileURL() : "?");
				const auto sub = menu->GetCraftingSubMenu();
				SKSE::log::info("  screen: {}", sub ? (OpenSmithingMenu() ? "improve (smithing)"s : std::format("another crafting screen ({})",
					Where(*reinterpret_cast<const std::uintptr_t*>(sub)))) : "none yet"s);
				if (menu->fxDelegate) {
					for (auto it = menu->fxDelegate->callbacks.begin(); it != menu->fxDelegate->callbacks.end(); ++it) {
						const auto where = Follow(reinterpret_cast<std::uintptr_t>(it->second.callback));
						SKSE::log::info("  Flash call {:<24} answered by {}{}", it->first.c_str(), where,
							NotTheGame(where) ? "   <-- CHANGED BY A MOD" : "");
					}
				}
				DumpState("opened", true);
			});
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	MenuSink g_menuSink;

	void LogOwners()
	{
		SKSE::log::info("Who owns the game code the improve screen uses (SkyrimSE.exe = the game's own):");
		LogVtable("CraftingMenu", RE::VTABLE_CraftingMenu[0], 9);
		LogVtable("SmithingMenu", RE::VTABLE_CraftingSubMenus__SmithingMenu[0], 8);
		LogVtable("SmithingMenu (bench events)", RE::VTABLE_CraftingSubMenus__SmithingMenu[1], 2);
		LogVtable("SmithingConfirmCallback", RE::VTABLE_CraftingSubMenus__SmithingMenu__SmithingConfirmCallback[0], 2);
		LogVtable("FxDelegate", RE::VTABLE_FxDelegate[0], 2);
		LogOwner("CraftingSubMenu::UpdateCraftingInfo", REL::RelocationID(50461, 51364).address());
		LogOwner("TESCondition::IsTrue", REL::RelocationID(29074, 29888).address());
		LogOwner("TESConditionItem::IsTrue", REL::RelocationID(29090, 29924).address());
		LogOwner("ShowHUDMessage (notifications)", REL::RelocationID(52050, 52933).address());
	}

	void Install()
	{
		LogOwners();  // before our own hooks, so the log shows the other mods'
		REL::Relocation<std::uintptr_t> fx{ RE::VTABLE_FxDelegate[0] };
		FxCallback::func = fx.write_vfunc(1, FxCallback::thunk);
		REL::Relocation<std::uintptr_t> sm{ RE::VTABLE_CraftingSubMenus__SmithingMenu[0] };
		SmithingAccept::func = sm.write_vfunc(1, SmithingAccept::thunk);
		SmithingList::func = sm.write_vfunc(2, SmithingList::thunk);
		SmithingInput::func = sm.write_vfunc(5, SmithingInput::thunk);
		REL::Relocation<std::uintptr_t> cb{ RE::VTABLE_CraftingSubMenus__SmithingMenu__SmithingConfirmCallback[0] };
		SmithingConfirm::func = cb.write_vfunc(1, SmithingConfirm::thunk);
		HookNotification();
		SKSE::log::info("Watching. Open a grindstone or workbench and try to improve something.");
	}
}

SKSEPluginLoad(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse, { .trampoline = true, .trampolineSize = 64 });
	SKSE::log::info("Smithing Tracer {} (a test tool; it only watches), game {}", "0.1.1", REL::Module::get().version().string());
	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		if (a_msg->type == SKSE::MessagingInterface::kDataLoaded) {
			Install();
			RE::UI::GetSingleton()->AddEventSink<RE::MenuOpenCloseEvent>(&g_menuSink);
		}
	});
	return true;
}
