// Who Are You? - SKSE plugin. GPL-3.0-or-later (see LICENSE.txt).
//
// Stage 9 (0.37.0): recognizing DLC and other mods' content (Docs/Stage9_Compatibility_Spec.md).
//
// When the game has loaded every plugin, this gives Who Are You?'s own keywords ("kinds") to the races and magic
// effects that fit, from every loaded plugin: the vanilla, DLC and Creation Club forms the compatibility files name,
// and what the rules below recognize. The perks and scripts check those keywords (next to the vanilla forms), so a
// new spider race or a new summoning spell from any mod counts like the vanilla ones. Nothing is saved and no
// plugin changes on disk: the keywords are given again at every game start.
//
// The compatibility files: Data\SKSE\Plugins\WhoAreYou\Compat\*.json, read in name order. Each is one JSON
// object; every key holds a string or a list of strings. "Plugin.esp|0x123" names a form by its plugin and its ID
// in that plugin (light plugins too):
//   "<kind>"                 forms that are this kind (races; magic effects; spells for the carried kinds)
//   "not_<kind>"             forms that are never this kind, whatever else says so (this wins over everything)
//   "<kind>_keyword"         the keyword the kind gives (the mod's own file sets it)
//   "<kind>_skeletons"       race rule: the race's skeleton is under one of these folders (inside meshes\)
//   "<kind>_words"           race rule: the race's editor ID or name contains one of these (any case)
//   "<kind>_skip"            race rule: never a race with one of these keywords
//   "<kind>_need"            race rule: only races with all of these keywords
//   "<kind>_race_keywords"   summons: the summoned creature's race has one of these keywords
//   "<kind>_fallback"        summons: when the creature's race can't be worked out, the effect has one of these
//   "<kind>_carriers"        carried spells: carried by races of "kind:<name>", or races with one of these keywords
//   "<kind>_resists"         carried spells: only effects resisted by one of these (PoisonResist, FireResist, ...)
// Lists from several files add up. Other keys are ignored, so a "_comment" key can explain a file. A form from a
// plugin that isn't loaded is skipped quietly, so one file can name optional mods.
#include "compat.h"

#include <algorithm>
#include <cctype>
#include <cstdlib>
#include <filesystem>
#include <format>
#include <fstream>
#include <map>
#include <optional>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace compat
{
	namespace
	{
		using namespace std::literals;

		// ------------------------------------------------------------------ a small JSON reader
		// Enough for the compatibility files: one object whose values are strings, lists of strings or anything
		// else (skipped).
		struct Reader
		{
			std::string_view s;
			std::size_t      p = 0;
			bool             ok = true;

			void Space()
			{
				while (p < s.size() && (s[p] == ' ' || s[p] == '\t' || s[p] == '\r' || s[p] == '\n')) {
					++p;
				}
			}
			bool Eat(char a_c)
			{
				Space();
				if (p < s.size() && s[p] == a_c) {
					++p;
					return true;
				}
				return false;
			}
			bool At(char a_c)
			{
				Space();
				return p < s.size() && s[p] == a_c;
			}
			std::optional<std::string> String()
			{
				if (!At('"')) {
					ok = false;
					return std::nullopt;
				}
				++p;
				std::string out;
				while (p < s.size() && s[p] != '"') {
					const char c = s[p++];
					if (c != '\\' || p >= s.size()) {
						out += c;
						continue;
					}
					const char e = s[p++];
					switch (e) {
					case 'n':
						out += '\n';
						break;
					case 't':
						out += '\t';
						break;
					case 'r':
					case 'b':
					case 'f':
						break;
					case 'u':
						{
							unsigned v = 0;
							for (int i = 0; i < 4 && p < s.size(); ++i) {
								const char h = static_cast<char>(std::tolower(static_cast<unsigned char>(s[p++])));
								v = (v << 4) | static_cast<unsigned>(h >= 'a' ? h - 'a' + 10 : h - '0');
							}
							out += v < 0x80 ? static_cast<char>(v) : '?';
						}
						break;
					default:
						out += e;  // \" \\ \/
						break;
					}
				}
				if (p >= s.size()) {
					ok = false;
					return std::nullopt;
				}
				++p;
				return out;
			}
			void Skip()  // any value
			{
				Space();
				if (p >= s.size()) {
					ok = false;
					return;
				}
				const char c = s[p];
				if (c == '"') {
					String();
					return;
				}
				if (c == '{' || c == '[') {
					const char close = c == '{' ? '}' : ']';
					++p;
					if (Eat(close)) {
						return;
					}
					while (ok) {
						if (c == '{' && (!String() || !Eat(':'))) {
							ok = false;
							return;
						}
						Skip();
						if (Eat(',')) {
							continue;
						}
						if (!Eat(close)) {
							ok = false;
						}
						return;
					}
					return;
				}
				const auto start = p;  // a number, true, false or null
				while (p < s.size() && s[p] != ',' && s[p] != '}' && s[p] != ']' && !std::isspace(static_cast<unsigned char>(s[p]))) {
					++p;
				}
				ok = p > start;
			}
		};

		using Entries = std::vector<std::pair<std::string, std::vector<std::string>>>;

		bool ParseFile(std::string_view a_text, Entries& a_out)
		{
			if (a_text.starts_with("\xEF\xBB\xBF"sv)) {
				a_text.remove_prefix(3);  // UTF-8 BOM
			}
			Reader r{ a_text };
			if (!r.Eat('{')) {
				return false;
			}
			if (r.Eat('}')) {
				return true;
			}
			while (r.ok) {
				auto key = r.String();
				if (!key || !r.Eat(':')) {
					return false;
				}
				std::vector<std::string> values;
				if (r.At('"')) {
					if (auto v = r.String()) {
						values.push_back(std::move(*v));
					}
				} else if (r.At('[')) {
					++r.p;
					if (!r.Eat(']')) {
						while (r.ok) {
							if (r.At('"')) {
								if (auto v = r.String()) {
									values.push_back(std::move(*v));
								}
							} else {
								r.Skip();
							}
							if (r.Eat(',')) {
								continue;
							}
							if (!r.Eat(']')) {
								r.ok = false;
							}
							break;
						}
					}
				} else {
					r.Skip();
				}
				if (!r.ok) {
					return false;
				}
				a_out.emplace_back(std::move(*key), std::move(values));
				if (r.Eat(',')) {
					continue;
				}
				return r.Eat('}');
			}
			return false;
		}

		// ------------------------------------------------------------------ helpers
		std::string Lower(std::string_view a_text)
		{
			std::string out(a_text);
			for (auto& c : out) {
				c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
			}
			return out;
		}

		std::string_view Trim(std::string_view a_text)
		{
			while (!a_text.empty() && std::isspace(static_cast<unsigned char>(a_text.front()))) {
				a_text.remove_prefix(1);
			}
			while (!a_text.empty() && std::isspace(static_cast<unsigned char>(a_text.back()))) {
				a_text.remove_suffix(1);
			}
			return a_text;
		}

		// "actors\FrostbiteSpider\" or "Meshes/Actors/..." -> "actors/frostbitespider/"
		std::string PathKey(std::string_view a_path)
		{
			auto out = Lower(Trim(a_path));
			std::ranges::replace(out, '\\', '/');
			if (out.starts_with("meshes/")) {
				out.erase(0, 7);
			}
			return out;
		}

		// "Plugin.esp|0x123" -> the form (nullptr if the plugin isn't loaded or has no such form)
		RE::TESForm* FormFrom(std::string_view a_text, bool& a_notLoaded)
		{
			a_notLoaded = false;
			const auto bar = a_text.find('|');
			if (bar == std::string_view::npos) {
				return nullptr;
			}
			const auto file = Trim(a_text.substr(0, bar));
			const std::string id(Trim(a_text.substr(bar + 1)));
			const auto handler = RE::TESDataHandler::GetSingleton();
			if (!handler || !handler->LookupModByName(file)) {
				a_notLoaded = true;
				return nullptr;
			}
			char* end = nullptr;
			const auto local = static_cast<RE::FormID>(std::strtoul(id.c_str(), &end, 16));
			if (end == id.c_str()) {
				return nullptr;
			}
			return handler->LookupForm(local & 0xFFFFFF, file);
		}

		std::string FileOf(const RE::TESForm* a_form)
		{
			const auto file = a_form ? a_form->GetFile(0) : nullptr;
			return file ? std::string(file->GetFilename()) : "?"s;
		}

		std::string NameOf(RE::TESForm* a_form)
		{
			if (!a_form) {
				return "?";
			}
			std::string name = a_form->GetFormEditorID();
			if (name.empty()) {
				name = a_form->GetName();
			}
			return std::format("{} {:08X} [{}]", name.empty() ? "(no name)"s : name, a_form->GetFormID(), FileOf(a_form));
		}

		std::optional<RE::ActorValue> Resist(std::string_view a_name)
		{
			const auto n = Lower(Trim(a_name));
			if (n == "poisonresist") {
				return RE::ActorValue::kPoisonResist;
			}
			if (n == "fireresist" || n == "resistfire") {
				return RE::ActorValue::kResistFire;
			}
			if (n == "frostresist" || n == "resistfrost") {
				return RE::ActorValue::kResistFrost;
			}
			if (n == "shockresist" || n == "electricresist" || n == "resistshock") {
				return RE::ActorValue::kResistShock;
			}
			return std::nullopt;
		}

		// ------------------------------------------------------------------ the kinds
		enum class Rule
		{
			kRace,         // races: skeleton / words / keywords
			kSummon,       // magic effects that summon (by the creature's race) or raise the dead (undead)
			kBanish,       // magic effects of the Banish archetype
			kThrownLight,  // magic effects of the Light archetype that are aimed (Magelight, not Candlelight)
			kCarried       // magic effects of spells carried by some creatures (their poison, their breath)
		};

		struct Kind
		{
			std::string_view                  name;
			std::string_view                  label;  // for the MCM's summary
			Rule                              rule;
			RE::BGSKeyword*                   keyword = nullptr;
			std::vector<RE::TESForm*>         add;
			std::unordered_set<RE::TESForm*>  never;
			std::vector<std::string>          skeletons;
			std::vector<std::string>          words;
			std::vector<RE::BGSKeyword*>      skip;
			std::vector<RE::BGSKeyword*>      need;
			std::vector<RE::BGSKeyword*>      raceKeywords;
			std::vector<RE::BGSKeyword*>      fallback;
			std::vector<std::size_t>          carrierKinds;
			std::vector<RE::BGSKeyword*>      carrierKeywords;
			std::vector<RE::ActorValue>       resists;
			std::vector<RE::TESForm*>         tagged;  // the result
			std::unordered_set<RE::TESForm*>  taggedSet;
			std::size_t                       byRule = 0;

			bool Tag(RE::TESForm* a_form, bool a_rule)
			{
				if (!a_form || never.contains(a_form) || !taggedSet.insert(a_form).second) {
					return false;
				}
				tagged.push_back(a_form);
				byRule += a_rule ? 1 : 0;
				return true;
			}
		};

		std::vector<Kind>                                g_kinds;
		std::unordered_map<RE::TESRace*, RE::TESRace*>   g_people;  // a people race -> the vanilla race it counts as
		std::string                                      g_summary = "The compatibility files have not been read yet.";
		std::vector<std::string>                         g_problems;
		bool                                             g_done = false;

		void MakeKinds()
		{
			g_kinds = {
				{ "spider", "spiders", Rule::kRace },
				{ "wolf", "wolves", Rule::kRace },
				{ "bear", "bears", Rule::kRace },
				{ "falmer", "Falmer", Rule::kRace },
				{ "werewolf", "werewolves", Rule::kRace },
				{ "frost_atronach", "frost atronachs", Rule::kRace },
				{ "small_animal", "small animals", Rule::kRace },
				{ "fleeing_animal", "animals that flee", Rule::kRace },
				{ "nord", "Nords", Rule::kRace },
				{ "imperial", "Imperials", Rule::kRace },
				{ "breton", "Bretons", Rule::kRace },
				{ "redguard", "Redguards", Rule::kRace },
				{ "orsimer", "Orsimer", Rule::kRace },
				{ "dunmer", "Dunmer", Rule::kRace },
				{ "bosmer", "Bosmer", Rule::kRace },
				{ "altmer", "Altmer", Rule::kRace },
				{ "khajiit", "Khajiit", Rule::kRace },
				{ "argonian", "Argonians", Rule::kRace },
				{ "summon_daedra", "daedra summons", Rule::kSummon },
				{ "summon_undead", "undead summons", Rule::kSummon },
				{ "falmer_poison", "Falmer poison", Rule::kCarried },
				{ "spider_venom", "spider venom", Rule::kCarried },
				{ "dragon_breath", "dragon breath", Rule::kCarried },
				{ "banish", "banishing", Rule::kBanish },
				{ "thrown_light", "thrown light", Rule::kThrownLight },
			};
		}
		constexpr std::size_t FIRST_PEOPLE = 8;   // nord .. argonian
		constexpr std::size_t LAST_PEOPLE = 17;

		Kind* FindKind(std::string_view a_name)
		{
			for (auto& k : g_kinds) {
				if (k.name == a_name) {
					return &k;
				}
			}
			return nullptr;
		}

		// ------------------------------------------------------------------ reading the files
		void ReadFiles()
		{
			const std::filesystem::path folder{ "Data/SKSE/Plugins/WhoAreYou/Compat" };
			std::vector<std::filesystem::path> files;
			std::error_code ec;
			for (const auto& entry : std::filesystem::directory_iterator(folder, ec)) {
				if (entry.is_regular_file() && Lower(entry.path().extension().string()) == ".json") {
					files.push_back(entry.path());
				}
			}
			std::ranges::sort(files, [](const auto& a, const auto& b) { return Lower(a.filename().string()) < Lower(b.filename().string()); });
			if (files.empty()) {
				g_problems.push_back("No compatibility files in Data\\SKSE\\Plugins\\WhoAreYou\\Compat.");
				SKSE::log::warn("Compat: no files in {}", folder.string());
			}
			std::vector<std::pair<std::string, std::string>> carriers;  // kind, "kind:x" or a keyword
			for (const auto& path : files) {
				std::ifstream in(path, std::ios::binary);
				std::stringstream text;
				text << in.rdbuf();
				Entries entries;
				const auto fileName = path.filename().string();
				if (!ParseFile(text.str(), entries)) {
					g_problems.push_back("Could not read " + fileName + " (not a JSON object of strings and lists).");
					SKSE::log::error("Compat: could not read {} (it must be one JSON object of strings and lists)", fileName);
					continue;
				}
				std::size_t forms = 0, notLoaded = 0, missing = 0;
				for (auto& [rawKey, values] : entries) {
					const std::string key = Lower(rawKey);
					auto formsOf = [&](auto&& a_each) {
						for (const auto& v : values) {
							bool off = false;
							if (const auto form = FormFrom(v, off)) {
								++forms;
								a_each(form);
							} else if (off) {
								++notLoaded;
							} else {
								++missing;
								SKSE::log::warn("Compat: {}: \"{}\" in {} is not a form", fileName, v, rawKey);
							}
						}
					};
					auto keywords = [&](std::vector<RE::BGSKeyword*>& a_list) {
						formsOf([&](RE::TESForm* f) {
							if (const auto kw = f->As<RE::BGSKeyword>()) {
								a_list.push_back(kw);
							}
						});
					};
					if (key.starts_with("not_")) {
						if (auto k = FindKind(std::string_view(key).substr(4))) {
							formsOf([&](RE::TESForm* f) { k->never.insert(f); });
						}
						continue;
					}
					if (auto k = FindKind(key)) {
						formsOf([&](RE::TESForm* f) { k->add.push_back(f); });
						continue;
					}
					const auto cut = key.rfind('_');
					Kind* k = nullptr;
					std::string field;
					// the field names have no '_' of their own except race_keywords
					if (key.ends_with("_race_keywords")) {
						k = FindKind(std::string_view(key).substr(0, key.size() - 14));
						field = "race_keywords";
					} else if (cut != std::string::npos) {
						k = FindKind(std::string_view(key).substr(0, cut));
						field = key.substr(cut + 1);
					}
					if (!k) {
						if (!key.starts_with("_")) {
							SKSE::log::info("Compat: {}: \"{}\" is not a kind or a kind's setting (ignored)", fileName, rawKey);
						}
						continue;
					}
					if (field == "keyword") {
						formsOf([&](RE::TESForm* f) {
							if (const auto kw = f->As<RE::BGSKeyword>()) {
								k->keyword = kw;
							}
						});
					} else if (field == "skeletons") {
						for (const auto& v : values) {
							k->skeletons.push_back(PathKey(v));
						}
					} else if (field == "words") {
						for (const auto& v : values) {
							if (!Trim(v).empty()) {
								k->words.push_back(Lower(Trim(v)));
							}
						}
					} else if (field == "skip") {
						keywords(k->skip);
					} else if (field == "need") {
						keywords(k->need);
					} else if (field == "race_keywords") {
						keywords(k->raceKeywords);
					} else if (field == "fallback") {
						keywords(k->fallback);
					} else if (field == "carriers") {
						for (const auto& v : values) {
							carriers.emplace_back(std::string(k->name), v);
						}
					} else if (field == "resists") {
						for (const auto& v : values) {
							if (const auto av = Resist(v)) {
								k->resists.push_back(*av);
							} else {
								SKSE::log::warn("Compat: {}: \"{}\" is not a resistance", fileName, v);
							}
						}
					} else {
						SKSE::log::info("Compat: {}: \"{}\" is not a kind's setting (ignored)", fileName, rawKey);
					}
				}
				SKSE::log::info("Compat: read {} ({} forms, {} from plugins not loaded, {} not found)", fileName, forms, notLoaded, missing);
			}
			for (const auto& [kindName, carrier] : carriers) {
				const auto k = FindKind(kindName);
				const auto low = Lower(Trim(carrier));
				if (low.starts_with("kind:")) {
					const auto other = FindKind(std::string_view(low).substr(5));
					if (other && other->rule == Rule::kRace) {
						k->carrierKinds.push_back(static_cast<std::size_t>(other - g_kinds.data()));
					}
					continue;
				}
				bool off = false;
				if (const auto f = FormFrom(carrier, off); f && f->As<RE::BGSKeyword>()) {
					k->carrierKeywords.push_back(f->As<RE::BGSKeyword>());
				}
			}
		}

		// ------------------------------------------------------------------ races
		bool HasAny(RE::BGSKeywordForm* a_form, const std::vector<RE::BGSKeyword*>& a_keywords)
		{
			return a_form && std::ranges::any_of(a_keywords, [&](RE::BGSKeyword* kw) { return a_form->HasKeyword(kw); });
		}

		void TagRaces()
		{
			const auto handler = RE::TESDataHandler::GetSingleton();
			for (auto& k : g_kinds) {
				if (k.rule != Rule::kRace) {
					continue;
				}
				for (const auto f : k.add) {
					if (const auto race = f->As<RE::TESRace>()) {
						k.Tag(race, false);
					}
				}
			}
			for (const auto race : handler->GetFormArray<RE::TESRace>()) {
				if (!race) {
					continue;
				}
				const auto names = Lower(std::string(race->GetFormEditorID()) + " " + race->GetFullName());
				const std::string skel[2] = { PathKey(race->skeletonModels[0].GetModel()), PathKey(race->skeletonModels[1].GetModel()) };
				for (auto& k : g_kinds) {
					if (k.rule != Rule::kRace || (k.skeletons.empty() && k.words.empty())) {
						continue;
					}
					if (!k.skeletons.empty() && !std::ranges::any_of(k.skeletons, [&](const std::string& s) {
							return (!skel[0].empty() && skel[0].starts_with(s)) || (!skel[1].empty() && skel[1].starts_with(s));
						})) {
						continue;
					}
					if (!k.words.empty() && !std::ranges::any_of(k.words, [&](const std::string& w) { return names.find(w) != std::string::npos; })) {
						continue;
					}
					if (HasAny(race, k.skip) || !std::ranges::all_of(k.need, [&](RE::BGSKeyword* kw) { return race->HasKeyword(kw); })) {
						continue;
					}
					k.Tag(race, true);
				}
			}
			// people: each race counts as the first vanilla race its kind names (NordRace for nord)
			for (std::size_t i = FIRST_PEOPLE; i <= LAST_PEOPLE && i < g_kinds.size(); ++i) {
				auto& k = g_kinds[i];
				RE::TESRace* vanilla = nullptr;
				for (const auto f : k.add) {
					if ((vanilla = f->As<RE::TESRace>()) != nullptr) {
						break;
					}
				}
				for (const auto f : k.tagged) {
					if (const auto race = f->As<RE::TESRace>(); race && vanilla) {
						g_people.emplace(race, vanilla);  // the first kind wins
					}
				}
			}
		}

		// ------------------------------------------------------------------ magic effects
		RE::TESRace* RaceOf(RE::TESForm* a_form, int a_depth = 0)
		{
			if (!a_form || a_depth > 8) {
				return nullptr;
			}
			if (const auto npc = a_form->As<RE::TESNPC>()) {
				// a template that gives its traits gives the race
				if (npc->baseTemplateForm && npc->actorData.templateUseFlags.any(RE::ACTOR_BASE_DATA::TEMPLATE_USE_FLAG::kTraits)) {
					if (const auto race = RaceOf(npc->baseTemplateForm, a_depth + 1)) {
						return race;
					}
				}
				return npc->GetRace();
			}
			if (const auto list = a_form->As<RE::TESLevCharacter>()) {
				for (const auto& entry : list->entries) {
					if (const auto race = RaceOf(entry.form, a_depth + 1)) {
						return race;
					}
				}
			}
			return nullptr;
		}

		void SpellsOf(RE::TESSpellList::SpellData* a_data, std::vector<RE::SpellItem*>& a_out)
		{
			if (!a_data) {
				return;
			}
			for (std::uint32_t i = 0; a_data->spells && i < a_data->numSpells; ++i) {
				if (a_data->spells[i]) {
					a_out.push_back(a_data->spells[i]);
				}
			}
			for (std::uint32_t i = 0; a_data->shouts && i < a_data->numShouts; ++i) {
				if (const auto shout = a_data->shouts[i]) {
					for (const auto& v : shout->variations) {
						if (v.spell) {
							a_out.push_back(v.spell);
						}
					}
				}
			}
		}

		void SpellsOfRace(RE::TESRace* a_race, std::vector<RE::SpellItem*>& a_out)
		{
			SpellsOf(a_race->actorEffects, a_out);
			if (const auto map = a_race->attackDataMap.get()) {
				for (const auto& entry : map->attackDataMap) {
					if (const auto& attack = entry.second; attack && attack->data.attackSpell) {
						a_out.push_back(attack->data.attackSpell);
					}
				}
			}
		}

		void SpellsOfNPC(RE::TESNPC* a_npc, std::vector<RE::SpellItem*>& a_out)
		{
			SpellsOf(a_npc->actorEffects, a_out);
			for (std::uint32_t i = 0; a_npc->perks && i < a_npc->perkCount; ++i) {
				const auto perk = a_npc->perks[i].perk;
				if (!perk) {
					continue;
				}
				for (const auto entry : perk->perkEntries) {
					if (!entry || entry->GetType() != RE::PERK_ENTRY_TYPE::kEntryPoint) {
						continue;
					}
					const auto data = static_cast<RE::BGSEntryPointPerkEntry*>(entry)->functionData;
					if (data && data->GetType() == RE::BGSEntryPointFunctionData::ENTRY_POINT_FUNCTION_DATA::kSpellItem) {
						if (const auto spell = static_cast<RE::BGSEntryPointFunctionDataSpellItem*>(data)->spell) {
							a_out.push_back(spell);
						}
					}
				}
			}
		}

		bool Resisted(RE::EffectSetting* a_effect, const std::vector<RE::ActorValue>& a_resists)
		{
			return a_effect && std::ranges::find(a_resists, a_effect->data.resistVariable) != a_resists.end();
		}

		void TagEffects()
		{
			const auto handler = RE::TESDataHandler::GetSingleton();
			const auto summonUndead = FindKind("summon_undead");
			for (auto& k : g_kinds) {
				if (k.rule == Rule::kRace) {
					continue;
				}
				for (const auto f : k.add) {
					if (const auto effect = f->As<RE::EffectSetting>()) {
						k.Tag(effect, false);
					} else if (const auto item = f->As<RE::MagicItem>(); item && k.rule != Rule::kCarried) {
						for (const auto e : item->effects) {
							if (e && e->baseEffect) {
								k.Tag(e->baseEffect, false);
							}
						}
					}
				}
			}
			// summons, banishing, thrown light: by the effect itself
			for (const auto effect : handler->GetFormArray<RE::EffectSetting>()) {
				if (!effect) {
					continue;
				}
				using A = RE::EffectSetting::Archetype;
				const auto archetype = effect->GetArchetype();
				if (archetype == A::kReanimate && summonUndead) {
					summonUndead->Tag(effect, true);  // raising the dead
				} else if (archetype == A::kSummonCreature) {
					const auto race = RaceOf(effect->data.associatedForm);
					for (auto& k : g_kinds) {
						if (k.rule == Rule::kSummon && (race ? HasAny(race, k.raceKeywords) : HasAny(effect, k.fallback))) {
							k.Tag(effect, true);
						}
					}
				}
				for (auto& k : g_kinds) {
					if ((k.rule == Rule::kBanish && archetype == A::kBanish) ||
						(k.rule == Rule::kThrownLight && archetype == A::kLight && effect->data.delivery == RE::MagicSystem::Delivery::kAimed)) {
						k.Tag(effect, true);
					}
				}
			}
			// poison and breath: the spells the creatures carry (their spell lists and shouts, their race's attacks,
			// their perks' hit spells), and the spells the files name. An effect counts only when every spell,
			// enchantment, potion, scroll and ingredient that uses it is one of those, so an effect the player's
			// own spells share (a frost slow) never counts.
			bool anyCarried = false;
			for (const auto& k : g_kinds) {
				anyCarried = anyCarried || (k.rule == Rule::kCarried && !k.resists.empty());
			}
			if (!anyCarried) {
				return;
			}
			std::unordered_map<RE::EffectSetting*, std::vector<RE::MagicItem*>> users;
			auto noteUsers = [&]<class T>() {
				for (const auto item : handler->GetFormArray<T>()) {
					if (!item) {
						continue;
					}
					for (const auto e : item->effects) {
						if (e && e->baseEffect) {
							users[e->baseEffect].push_back(item);
						}
					}
				}
			};
			noteUsers.template operator()<RE::SpellItem>();
			noteUsers.template operator()<RE::EnchantmentItem>();
			noteUsers.template operator()<RE::AlchemyItem>();
			noteUsers.template operator()<RE::ScrollItem>();
			noteUsers.template operator()<RE::IngredientItem>();

			for (auto& k : g_kinds) {
				if (k.rule != Rule::kCarried || k.resists.empty()) {
					continue;
				}
				auto carries = [&](RE::TESRace* a_race) {
					if (!a_race) {
						return false;
					}
					for (const auto i : k.carrierKinds) {
						if (g_kinds[i].taggedSet.contains(a_race)) {
							return true;
						}
					}
					return HasAny(a_race, k.carrierKeywords);
				};
				std::vector<RE::SpellItem*> found;
				for (const auto race : handler->GetFormArray<RE::TESRace>()) {
					if (race && carries(race)) {
						SpellsOfRace(race, found);
					}
				}
				for (const auto npc : handler->GetFormArray<RE::TESNPC>()) {
					if (npc && carries(RaceOf(npc))) {
						SpellsOfNPC(npc, found);
					}
				}
				std::unordered_set<RE::MagicItem*> candidates;
				std::unordered_set<RE::MagicItem*> named;
				for (const auto f : k.add) {
					if (const auto item = f->As<RE::MagicItem>()) {
						candidates.insert(item);
						named.insert(item);
					}
				}
				for (const auto spell : found) {
					if (std::ranges::any_of(spell->effects, [&](RE::Effect* e) { return e && Resisted(e->baseEffect, k.resists); })) {
						candidates.insert(spell);
					}
				}
				for (const auto item : candidates) {
					for (const auto e : item->effects) {
						if (!e || !Resisted(e->baseEffect, k.resists)) {
							continue;
						}
						const auto& who = users[e->baseEffect];
						if (std::ranges::all_of(who, [&](RE::MagicItem* m) { return candidates.contains(m); })) {
							k.Tag(e->baseEffect, !named.contains(item));
						}
					}
				}
			}
		}

		// ------------------------------------------------------------------ giving the keywords
		void GiveKeywords()
		{
			std::set<std::string> plugins;
			std::size_t total = 0;
			std::string groups[3];  // creatures, people, magic
			for (auto& k : g_kinds) {
				if (!k.keyword) {
					if (!k.tagged.empty()) {
						g_problems.push_back(std::format("No keyword for {}.", k.name));
					}
					SKSE::log::error("Compat: no keyword for {} (WhoAreYou_Base.json missing or old?)", k.name);
					continue;
				}
				std::size_t given = 0;
				std::set<std::string> kindPlugins;
				for (const auto f : k.tagged) {
					const auto keywords = f->As<RE::BGSKeywordForm>();
					if (!keywords) {
						continue;
					}
					if (!keywords->HasKeyword(k.keyword)) {
						keywords->AddKeyword(k.keyword);
					}
					++given;
					kindPlugins.insert(FileOf(f));
					SKSE::log::info("Compat: {} + {}", k.name, NameOf(f));
				}
				for (const auto& p : kindPlugins) {
					plugins.insert(p);
				}
				total += given;
				SKSE::log::info("Compat: {}: {} ({} by the rules) from {} plugins", k.name, given, k.byRule, kindPlugins.size());
				const auto index = static_cast<std::size_t>(&k - g_kinds.data());
				auto&      line = groups[k.rule != Rule::kRace ? 2 : index >= FIRST_PEOPLE ? 1 : 0];
				line += std::format("{}{} {}", line.empty() ? "" : ", ", k.label, given);
			}
			g_summary = std::format("Recognized at game start ({} in all, from {} plugins):\nCreature races: {}\nPeople's races: {}\n"
									"Magic effects: {}\nThe full list is in WhoAreYou.log.",
				total, plugins.size(), groups[0], groups[1], groups[2]);
			for (const auto& p : g_problems) {
				g_summary += "\n" + p;
			}
		}

		// ------------------------------------------------------------------ Papyrus
		RE::BSFixedString CompatSummary(RE::StaticFunctionTag*)
		{
			return RE::BSFixedString(g_summary);
		}

		// The vanilla race a people race counts as (NordRace for Dawnguard's DLC1NordRace), or None.
		RE::TESRace* PeopleRace(RE::StaticFunctionTag*, RE::TESRace* a_race)
		{
			if (!a_race || !g_done) {
				return nullptr;
			}
			const auto it = g_people.find(a_race);
			return it != g_people.end() ? it->second : nullptr;
		}
	}

	void Apply()
	{
		if (g_done) {
			return;
		}
		MakeKinds();
		ReadFiles();
		TagRaces();
		TagEffects();
		GiveKeywords();
		g_done = true;
	}

	RE::BGSKeyword* KindKeyword(std::string_view a_kind)
	{
		if (!g_done) {
			return nullptr;
		}
		const auto k = FindKind(a_kind);
		return k ? k->keyword : nullptr;
	}

	bool RegisterPapyrus(RE::BSScript::IVirtualMachine* a_vm)
	{
		a_vm->RegisterFunction("CompatSummary"sv, "WAY_Native"sv, CompatSummary);
		a_vm->RegisterFunction("PeopleRace"sv, "WAY_Native"sv, PeopleRace);
		return true;
	}
}
