using System;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
using System.Threading;

internal static class UpdateTests
{
    const string Old = "windows-9-abc0123", New = "windows-10-123abcd";
    static void Check(bool ok, string name)
    {
        if (!ok) throw new Exception(name);
        Console.WriteLine("PASS " + name);
    }
    static void Reject(Action action, string name)
    {
        try { action(); } catch (Exception e) {
            if (!(e is InvalidDataException || e is IOException || e is OperationCanceledException)) throw;
            Check(true, name); return;
        }
        throw new Exception("accepted " + name);
    }
    static MemoryStream Package(string tag, string extra)
    {
        var data = new MemoryStream();
        using (var zip = new ZipArchive(data, ZipArchiveMode.Create, true)) {
            foreach (var file in Install.Files)
                using (var s = new StreamWriter(zip.CreateEntry("game/" + file).Open()))
                    s.Write(file == "version.txt" ? tag : "new " + file);
            foreach (var file in new[] { "DragonRace.exe", "README-ko.md", extra })
                if (file != null) using (var s = new StreamWriter(zip.CreateEntry(file).Open())) s.Write("launcher");
        }
        data.Position = 0;
        return data;
    }
    static Release Read(MemoryStream data)
    {
        string hash;
        using (var sha = SHA256.Create()) hash = BitConverter.ToString(sha.ComputeHash(data.ToArray())).Replace("-", "").ToLowerInvariant();
        return Release.Parse("{\"tag_name\":\"" + New + "\",\"draft\":false,\"prerelease\":false,\"assets\":[{\"name\":\"" +
            Release.Asset + "\",\"state\":\"uploaded\",\"size\":" + data.Length + ",\"digest\":\"sha256:" + hash + "\"}]}");
    }
    public static void Main()
    {
        var root = AppDomain.CurrentDomain.BaseDirectory;
        var files = new Install(root);
        Directory.CreateDirectory(files.Game);
        foreach (var file in Install.Files)
            File.WriteAllText(Path.Combine(files.Game, file), file == "version.txt" ? Old : "old");
        var sibling = Path.Combine(root, "world-tour.cfg");
        File.WriteAllText(sibling, "unchanged");
        var zip = Package(New, null);
        var info = Read(zip);
        Check(info.NewerThan("windows-0-1af9993"), "upgrade pre-release installation");
        Check(info.NewerThan(Old) && !info.NewerThan(New) && !info.NewerThan("windows-11-123abcd"), "numeric ordering, no reinstall or downgrade");
        Reject(() => Release.Number("windows-1-abcd123/../bad"), "malformed tag");
        Reject(() => Release.Parse("{\"tag_name\":\"" + New + "\",\"assets\":[]}"), "missing release metadata");
        var bad = Package(New, "game/../world-tour.cfg");
        Reject(() => files.Stage(bad, Read(bad), CancellationToken.None), "traversal entry");
        var duplicate = Package(New, "game/DragonRace.exe");
        Reject(() => files.Stage(duplicate, Read(duplicate), CancellationToken.None), "duplicate executable");
        var mismatch = Package(Old, null);
        Reject(() => files.Stage(mismatch, Read(mismatch), CancellationToken.None), "version mismatch");
        var edited = new MemoryStream(zip.ToArray());
        edited.WriteByte(0);
        Reject(() => files.Stage(edited, info, CancellationToken.None), "corrupt digest");
        Reject(() => files.Stage(new MemoryStream(), info, CancellationToken.None), "truncated download");
        Reject(() => files.Stage(zip, info, new CancellationToken(true)), "cancelled update");
        Check(files.Version == Old, "existing installation unchanged");
        files.Stage(zip, info, CancellationToken.None);
        Reject(() => files.Activate(delegate { throw new IOException("Cannot launch"); }), "start failure");
        Check(files.Version == Old, "rollback after failed process start");
        Directory.Move(files.Game, files.Backup);
        files.Recover();
        Check(files.Version == Old, "recover after interrupted swap");
        files.Stage(zip, info, CancellationToken.None);
        files.Activate(delegate { Check(files.Version == New, "verified new version before launch"); });
        Check(File.ReadAllText(Path.Combine(files.Game, "DragonRace.pck")) == "new DragonRace.pck", "pack installed");
        Check(File.ReadAllText(sibling) == "unchanged", "adjacent save untouched");
        var custom = Path.Combine(files.Backup, "world-tour.cfg");
        File.WriteAllText(custom, "personal");
        Reject(() => files.Activate(delegate {}), "preserve unexpected files in previous directory");
        Check(File.ReadAllText(custom) == "personal" && files.Version == New, "custom file retained");
    }
}
