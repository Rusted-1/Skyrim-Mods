// Glad You're Here patch: hugs lower stress.
using System.Text;
using static MsgTool.Build;

namespace MsgTool;

public static class GYHPatch
{
    public const string ScriptName = "MoreStressGone_GYHScript";

    public static void Verify(string root, string snfPath, string gyhPath, string hugPexPath)
    {
        var patch = Patches.First(p => p.ScriptName == ScriptName);
        var pex = VerifyCommon(patch, root);
        var hug = Fn(pex, "OnGYHHug");

        // Script points at the right forms in the original mods.
        VerifyStressTotal(hug, snfPath);
        var gyh = Esp.Read(File.ReadAllBytes(gyhPath));
        var call = hug.Code.Where(i => i.Op == 0x19 && (string)i.Args[1].Val! == "GetFormFromFile").ElementAt(1);
        int gyhMasters = gyh.Header.Subs.Count(s => s.Type == "MAST");
        var fam = gyh.AllRecords().FirstOrDefault(r => (r.FormId >> 24) == gyhMasters && (r.FormId & 0xFFFFFF) == (uint)(int)call.VarArgs[0].Val!);
        Ok((string)call.VarArgs[1].Val! == "ImGladYoureHere.esp" && fam?.Type == "QUST" && fam.Edid == "WW42HugFamily",
            "form 0x21AF77 in ImGladYoureHere.esp is QUST WW42HugFamily");
        var npcProp = Encoding.ASCII.GetBytes("\x03\x00NPC\x03\x01");
        int Npc(Rec r) { var d = r.Get("VMAD")!.Data; int i = d.AsSpan().IndexOf(npcProp); return i < 0 ? -1 : BitConverter.ToInt32(d, i + npcProp.Length); }
        Ok(Npc(fam!) == 1, "WW42HugFamily runs the hug script with NPC = 1 (spouse and children)");
        Ok(Npc(gyh.AllRecords().First(r => r.Edid == "WW42HugFollower")) == 0, "WW42HugFollower runs it with NPC = 0 (everyone else)");

        // RetPerformedAnimation, which the script reads to skip refused hugs, is set right after the event is sent.
        var hugCode = Fn(PexFile.Read(File.ReadAllBytes(hugPexPath)), "HugActor").Code;
        int sent = hugCode.FindIndex(i => i.Op == 0x19 && (string)i.Args[1].Val! == "Send");
        Ok(sent >= 0 && hugCode.Skip(sent).Any(i => i.Args.Any(a => a.ToString().Contains("RetPerformedAnimation"))), "HugActor sets RetPerformedAnimation right after sending the event");

        // GYH's hug script really sends GYH_OnHugActor with (quest, actor).
        var code = Fn(PexFile.Read(File.ReadAllBytes(hugPexPath)), "HugActor").Code;
        int create = code.FindIndex(i => i.Op == 0x19 && (string)i.Args[1].Val! == "Create" && i.VarArgs.Count == 1 && (string)i.VarArgs[0].Val! == "GYH_OnHugActor");
        Ok(create >= 0, "WW42HugFollowerScript.HugActor creates mod event GYH_OnHugActor");
        var pushes = EventPushes(code, create);
        Ok(string.Join(" ", pushes).Equals("PushForm(self) PushForm(akTarget) Send()", StringComparison.OrdinalIgnoreCase),
            "it pushes (self, akTarget) then sends: " + string.Join(" ", pushes));
    }

    // Lists the ModEvent.Push*/Send calls after a ModEvent.Create, following "cast ::tempN x" back to x.
    public static List<string> EventPushes(List<Instr> code, int create)
    {
        var pushes = new List<string>();
        var castFrom = new Dictionary<string, string>();
        foreach (var i in code.Skip(create))
        {
            if (i.Op == CAST) castFrom[i.Args[0].ToString()] = i.Args[1].ToString();
            if (i.Op != 0x19 || !((string)i.Args[1].Val!).StartsWith("Push") && (string)i.Args[1].Val! != "Send") continue;
            var arg = i.VarArgs.Count > 1 ? i.VarArgs[1].ToString() : "";
            pushes.Add((string)i.Args[1].Val! + "(" + castFrom.GetValueOrDefault(arg, arg) + ")");
            if ((string)i.Args[1].Val! == "Send") break;
        }
        return pushes;
    }
}
