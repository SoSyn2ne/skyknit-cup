using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using System.Threading;
using System.Web.Script.Serialization;

internal sealed class Release
{
    internal const string Repo = "SoSyn2ne/skyknit-cup";
    internal const string Asset = "DragonRace-WorldTour-Windows-x64.zip";
    internal readonly string Tag, Hash;
    internal readonly long Size;
    internal string Url { get { return "https://github.com/" + Repo + "/releases/download/" + Tag + "/" + Asset; } }

    Release(string tag, string hash, long size) { Tag = tag; Hash = hash; Size = size; }
    internal static long Number(string tag)
    {
        // Zero is reserved for a local installation made before the first release.
        var match = Regex.Match(tag ?? "", @"\Awindows-(0|[1-9][0-9]{0,15})-[0-9a-f]{7}\z");
        if (!match.Success) throw new InvalidDataException("Invalid Windows version");
        return long.Parse(match.Groups[1].Value, CultureInfo.InvariantCulture);
    }
    internal bool NewerThan(string current) { return Number(Tag) > Number(current); }
    internal static Release Parse(string text)
    {
        var json = new JavaScriptSerializer { MaxJsonLength = 262144, RecursionLimit = 24 };
        var record = json.DeserializeObject(text) as Dictionary<string, object>;
        object assets, tag, draft, preview;
        if (record == null || !record.TryGetValue("draft", out draft) || !false.Equals(draft) ||
            !record.TryGetValue("prerelease", out preview) || !false.Equals(preview) ||
            !record.TryGetValue("tag_name", out tag) || !record.TryGetValue("assets", out assets) || !(assets is object[]))
            throw new InvalidDataException("Expected a published release");
        if (Number(tag as string) == 0) throw new InvalidDataException("Expected a published version");
        var items = ((object[])assets).OfType<Dictionary<string, object>>()
            .Where(item => item.ContainsKey("name") && Asset.Equals(item["name"])).ToArray();
        object digest, size, state;
        long length;
        if (items.Length != 1 || !items[0].TryGetValue("state", out state) || !"uploaded".Equals(state) ||
            !items[0].TryGetValue("digest", out digest) || !Regex.IsMatch(digest as string ?? "", @"\Asha256:[0-9a-f]{64}\z") ||
            !items[0].TryGetValue("size", out size) || !long.TryParse(Convert.ToString(size, CultureInfo.InvariantCulture), out length) ||
            length <= 0 || length > 1500000000)
            throw new InvalidDataException("Missing or invalid release asset");
        return new Release((string)tag, ((string)digest).Substring(7), length);
    }
}

// The launcher and user:// never enter the directory swap. Only the known
// package files are extracted, each to a new file on the same volume.
internal sealed class Install
{
    internal static readonly string[] Files = { "DragonRace.exe", "DragonRace.pck", "version.txt",
        "README-ko.md", "GODOT-LICENSE.txt", "GODOT-COPYRIGHT.txt" };
    internal readonly string Game, Backup;
    readonly string next;
    internal Install(string root)
    {
        Game = Path.Combine(root, "game");
        Backup = Path.Combine(root, ".dragon-previous");
        next = Path.Combine(root, ".dragon-next");
    }
    static string ReadVersion(string dir)
    {
        var tag = File.ReadAllText(Path.Combine(dir, "version.txt")).Trim();
        Release.Number(tag);
        return tag;
    }
    internal string Version { get { return ReadVersion(Game); } }
    static void CheckFolder(string path)
    {
        if ((File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0)
            throw new IOException("Linked update directory");
    }
    // No recursive deletion. If anything unfamiliar is present, preserve it.
    static void Clear(string dir)
    {
        if (!Directory.Exists(dir)) return;
        CheckFolder(dir);
        var files = Directory.GetFileSystemEntries(dir);
        foreach (string file in files)
            if (!Files.Contains(Path.GetFileName(file)) ||
                (File.GetAttributes(file) & (FileAttributes.Directory | FileAttributes.ReparsePoint)) != 0)
                throw new IOException("Unexpected backup contents");
        foreach (string file in files) File.Delete(file);
        Directory.Delete(dir);
    }
    internal void Recover()
    {
        if (!Directory.Exists(Game) && Directory.Exists(Backup)) {
            CheckFolder(Backup);
            Directory.Move(Backup, Game);
        }
        CheckFolder(Game);
    }
    internal void Stage(Stream data, Release release, CancellationToken cancel)
    {
        cancel.ThrowIfCancellationRequested();
        if (data.Length != release.Size) throw new InvalidDataException("Truncated download");
        data.Position = 0;
        using (var sha = SHA256.Create()) {
            var hash = BitConverter.ToString(sha.ComputeHash(data)).Replace("-", "").ToLowerInvariant();
            if (hash != release.Hash) throw new InvalidDataException("Release digest mismatch");
        }
        if (!release.NewerThan(Version)) throw new InvalidDataException("Stale update");
        data.Position = 0;
        Clear(next);
        Directory.CreateDirectory(next);
        CheckFolder(next);
        using (var zip = new ZipArchive(data, ZipArchiveMode.Read, true)) {
            var required = new HashSet<string>(Files.Select(file => "game/" + file), StringComparer.Ordinal);
            required.Add("DragonRace.exe");
            required.Add("README-ko.md");
            long remaining = 2000000000;
            foreach (var entry in zip.Entries) {
                if (!required.Remove(entry.FullName) || entry.Length <= 0 || entry.Length > remaining)
                    throw new InvalidDataException("Unexpected archive entry");
                remaining -= entry.Length;
            }
            if (required.Count != 0) throw new InvalidDataException("Incomplete archive");
            byte[] buf = new byte[131072];
            foreach (string file in Files) {
                var entry = zip.GetEntry("game/" + file);
                using (var src = entry.Open())
                using (var dst = new FileStream(Path.Combine(next, file), FileMode.CreateNew, FileAccess.Write)) {
                    int n;
                    while ((n = src.Read(buf, 0, buf.Length)) > 0) {
                        cancel.ThrowIfCancellationRequested();
                        if (dst.Position + n > entry.Length) throw new InvalidDataException("Oversized package member");
                        dst.Write(buf, 0, n);
                    }
                    if (dst.Length != entry.Length) throw new InvalidDataException("Missing package bytes");
                    dst.Flush(true);
                }
            }
        }
        if (ReadVersion(next) != release.Tag) throw new InvalidDataException("Incorrect package version");
    }
    internal void Discard() { Clear(next); }
    internal void Activate(Action start)
    {
        Clear(Backup);
        Directory.Move(Game, Backup);
        try {
            Directory.Move(next, Game);
            start();
        } catch {
            if (Directory.Exists(Game)) Directory.Move(Game, next);
            Directory.Move(Backup, Game);
            throw;
        }
    }
}
