// OStim patch: climaxing in an OStim scene, and Fertility Mode Reloaded conceptions, lower stress.
using System.Text.Json;
using System.Text.RegularExpressions;
using static MsgTool.Build;

namespace MsgTool;

public static class OStimPatch
{
    public const string ScriptName = "MoreStressGone_OStimScript";

    // The act tiers, highest first: (amount, AnyActionTag, AllActionTags, ActionTagBlacklist). Mirrors the .psc.
    public static readonly (int Amount, string AnyTag, string AllTags, string Blacklist)[] Tiers =
    {
        (20, "", "intercourse,vaginalpenetration", ""),
        (15, "", "intercourse,analpenetration", ""),
        (10, "oral", "", "nipplestimulation"),  // nipple licking/sucking count as 5
        (5, "sexual", "", ""),
    };

    // Which tier an action with these tags lands in (same rules as the script), or 0 if none.
    public static int TierFor(HashSet<string> tags) =>
        Tiers.FirstOrDefault(t =>
            (t.AnyTag == "" || t.AnyTag.Split(',').Any(tags.Contains)) &&
            (t.AllTags == "" || t.AllTags.Split(',').All(tags.Contains)) &&
            (t.Blacklist == "" || !t.Blacklist.Split(',').Any(tags.Contains))).Amount;

    public static Dictionary<string, HashSet<string>> ReadActionTags(string ostimRoot)
    {
        var result = new Dictionary<string, HashSet<string>>();
        foreach (var f in Directory.GetFiles(Path.Combine(ostimRoot, "SKSE", "Plugins", "OStim", "actions"), "*.json"))
        {
            using var doc = JsonDocument.Parse(File.ReadAllText(f), new JsonDocumentOptions { AllowTrailingCommas = true, CommentHandling = JsonCommentHandling.Skip });
            var tags = new HashSet<string>();
            if (doc.RootElement.TryGetProperty("tags", out var t))
                foreach (var e in t.EnumerateArray()) tags.Add(e.GetString()!.ToLowerInvariant());
            result[Path.GetFileNameWithoutExtension(f).ToLowerInvariant()] = tags;
        }
        return result;
    }

    public static void Verify(string root, string snfPath, string ostimRoot, string fmrScripts)
    {
        var patch = Patches.First(p => p.ScriptName == ScriptName);
        var pex = VerifyCommon(patch, root);
        VerifyStressTotal(Fn(pex, "LowerStress"), snfPath);

        // OStim API: the natives the script calls exist with the signatures it assumes.
        var src = Path.Combine(ostimRoot, "Scripts", "Source");
        var meta = File.ReadAllText(Path.Combine(src, "OMetadata.psc"));
        var thread = File.ReadAllText(Path.Combine(src, "OThread.psc"));
        Ok(Regex.IsMatch(meta, @"int Function FindActionSuperloadCSVv2\(string Id, [^)]*\bParticipantPositionsAny\b[^)]*\) Global Native"), "OMetadata.FindActionSuperloadCSVv2 exists");
        var calls = Fn(pex, "OnOStimOrgasm").Code.Where(i => i.Op == 0x19 && (string)i.Args[1].Val! == "FindActionSuperloadCSVv2").ToList();
        Ok(calls.Count == Tiers.Length && calls.Zip(Tiers).All(z => z.First.VarArgs.Count == 25 && (string)z.First.VarArgs[9].Val! == z.Second.AnyTag
            && (string)z.First.VarArgs[10].Val! == z.Second.AllTags && (string)z.First.VarArgs[12].Val! == z.Second.Blacklist), "the script searches for the four act tiers with the expected tags");
        Ok(meta.Contains("int Function GetActionActor(string Id, int Index) Global Native"), "OMetadata.GetActionActor(string, int) exists");
        Ok(meta.Contains("int Function GetActionTarget(string Id, int Index) Global Native"), "OMetadata.GetActionTarget(string, int) exists");
        Ok(thread.Contains("Actor[] Function GetActors(int ThreadID) Global Native"), "OThread.GetActors(int) exists");
        Ok(thread.Contains("Actor Function GetActor(int ThreadID, int Index) Global Native"), "OThread.GetActor(int, int) exists");
        var events = File.ReadAllText(Path.Combine(ostimRoot, "SKSE", "Plugins", "OStim", "list of mod events.txt"));
        Ok(events.Contains("Event OStimOrgasm(string EventName, string SceneID, float Index, Form Sender)")
           && events.Contains("these events only fire on the main thread"), "ostim_orgasm is a main-thread event with (SceneID, actor index, actor)");

        // Every OStim action lands in the tier the user asked for.
        var tags = ReadActionTags(ostimRoot);
        var expect = new Dictionary<string, int>
        {
            ["handjob"] = 5, ["footjob"] = 5, ["boobjob"] = 5, ["vaginalfingering"] = 5, ["malemasturbation"] = 5,
            ["blowjob"] = 10, ["deepthroating"] = 10, ["vulvaleating"] = 10, ["rimjob"] = 10, ["lickingnipple"] = 5, ["suckingnipple"] = 5,
            ["analsex"] = 15, ["vaginalsex"] = 20, ["kissing"] = 0, ["cuddling"] = 0,
        };
        foreach (var (action, amount) in expect)
            Ok(tags.ContainsKey(action) && TierFor(tags[action]) == amount, $"action '{action}' counts as {amount}");

        // FMR sends FMR_Conception with (mother, father, tracking index).
        var util = PexFile.Read(File.ReadAllBytes(Path.Combine(fmrScripts, "_JSW_BB_Utility.pex")));
        var send = Fn(util, "SendConceptionEvent");
        var fnParams = string.Join(", ", send.Params.Select(p => p.Type + " " + p.Name));
        int create = send.Code.FindIndex(i => i.Op == 0x19 && (string)i.Args[1].Val! == "Create" && i.VarArgs.Count == 1 && (string)i.VarArgs[0].Val! == "FMR_Conception");
        var pushes = create < 0 ? new List<string>() : GYHPatch.EventPushes(send.Code, create);
        Ok(fnParams == "Actor akMother, Form akFather, Int iTrackingIndex" && create >= 0, "FMR's SendConceptionEvent(Actor akMother, Form akFather, Int iTrackingIndex) creates FMR_Conception");
        Ok(string.Join(" ", pushes) == "PushForm(akMother) PushForm(akFather) PushInt(iTrackingIndex) Send()",
            "it pushes (mother, father, index) then sends: " + string.Join(" ", pushes));
    }

    // Prints every OStim action that can count, with its amount, for the docs.
    public static void Table(string ostimRoot)
    {
        foreach (var g in ReadActionTags(ostimRoot).Select(kv => (kv.Key, Amount: TierFor(kv.Value))).Where(x => x.Amount > 0)
                     .GroupBy(x => x.Amount).OrderByDescending(g => g.Key))
            Console.WriteLine($"| {g.Key} | {string.Join(", ", g.Select(x => x.Key).OrderBy(x => x))} |");
    }
}
