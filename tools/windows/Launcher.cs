using System;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Http;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;
using System.Diagnostics;
using System.Globalization;

internal static class Launcher
{
    static HttpClient Client(TimeSpan timeout)
    {
        var http = new HttpClient(new HttpClientHandler { AllowAutoRedirect = false, UseCookies = false });
        http.DefaultRequestHeaders.UserAgent.ParseAdd("DragonRace-Windows/1");
        http.Timeout = timeout;
        return http;
    }
    internal static async Task<Release> Latest()
    {
        using (var http = Client(TimeSpan.FromSeconds(4))) {
            http.MaxResponseContentBufferSize = 262144;
            string url = "https://api.github.com/repos/" + Release.Repo + "/releases/latest";
            return Release.Parse(await http.GetStringAsync(url).ConfigureAwait(false));
        }
    }
    static async Task Download(Release update, Stream file, IProgress<int> progress, CancellationToken cancel)
    {
        using (var http = Client(TimeSpan.FromSeconds(30)))
        using (var redirect = await http.GetAsync(update.Url, HttpCompletionOption.ResponseHeadersRead, cancel)) {
            var url = redirect.Headers.Location;
            if (redirect.StatusCode != HttpStatusCode.Found || url == null || !url.IsAbsoluteUri ||
                url.Scheme != "https" || !url.IsDefaultPort || url.UserInfo != "" ||
                (url.Host != "release-assets.githubusercontent.com" && url.Host != "objects.githubusercontent.com"))
                throw new InvalidDataException("Invalid release redirect");
            using (var res = await http.GetAsync(url, HttpCompletionOption.ResponseHeadersRead, cancel)) {
                res.EnsureSuccessStatusCode();
                if (res.Content.Headers.ContentLength.HasValue && res.Content.Headers.ContentLength != update.Size)
                    throw new InvalidDataException("Incorrect download size");
                using (var input = await res.Content.ReadAsStreamAsync())
                using (cancel.Register(input.Dispose)) {
                    byte[] buf = new byte[131072];
                    int n, last = -1;
                    while ((n = await input.ReadAsync(buf, 0, buf.Length, cancel)) > 0) {
                        if (file.Position + n > update.Size) throw new InvalidDataException("Oversized download");
                        file.Write(buf, 0, n);
                        int pct = (int)(file.Position * 100 / update.Size);
                        if (last != pct) progress.Report(last = pct);
                    }
                }
            }
        }
    }
    internal static async Task Prepare(Install install, Release update, IProgress<int> progress, CancellationToken token)
    {
        string part = Path.Combine(Path.GetDirectoryName(install.Game), ".dragon-" + Guid.NewGuid().ToString("N") + ".part");
        using (var deadline = CancellationTokenSource.CreateLinkedTokenSource(token))
        using (var file = new FileStream(part, FileMode.CreateNew, FileAccess.ReadWrite, FileShare.None, 131072, FileOptions.DeleteOnClose)) {
            deadline.CancelAfter(TimeSpan.FromMinutes(20));
            await Download(update, file, progress, deadline.Token);
            progress.Report(100);
            install.Stage(file, update, deadline.Token);
            deadline.Token.ThrowIfCancellationRequested();
        }
    }
    static void Start(Install install)
    {
        var info = new ProcessStartInfo(Path.Combine(install.Game, "DragonRace.exe"));
        info.WorkingDirectory = install.Game;
        info.UseShellExecute = false;
        using (var game = Process.Start(info)) {
            if (game == null || (game.WaitForExit(3000) && game.ExitCode != 0))
                throw new IOException("Failed to start Dragon Race");
        }
    }
    static void Error(string message)
    {
        MessageBox.Show(message, "드래곤 레이스", MessageBoxButtons.OK, MessageBoxIcon.Warning);
    }
    [STAThread]
    static void Main()
    {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
        using (var guard = new Mutex(false, @"Local\SkyknitCup.DragonRace.WindowsUpdate")) {
            try { if (!guard.WaitOne(0)) return; } catch (AbandonedMutexException) { }
            try {
                var install = new Install(AppDomain.CurrentDomain.BaseDirectory);
                install.Recover();
                Release update = null;
                try {
                    var check = Task.Run(() => Latest());
                    if (check.Wait(4000) && check.Result.NewerThan(install.Version)) update = check.Result;
                } catch (Exception) { /* A network or metadata failure must not prevent offline play. */ }
                if (update != null) {
                    using (var prompt = new UpdateWindow(install, update)) {
                        if (prompt.ShowDialog() == DialogResult.OK) {
                            try {
                                install.Activate(() => Start(install));
                                return;
                            } catch (Exception) {
                                install.Recover();
                                Error("새 버전을 시작하지 못했어요. 이전 버전으로 실행합니다.");
                            }
                        }
                    }
                }
                Start(install);
            } catch (Exception) {
                Error("게임을 시작할 수 없어요. ZIP 전체를 쓰기 가능한 폴더에 풀고 맨 위의 DragonRace.exe를 실행해 주세요.");
            } finally { guard.ReleaseMutex(); }
        }
    }
}

internal sealed class UpdateWindow : Form
{
    readonly Label headline = new Label(), detail = new Label(), status = new Label();
    readonly Button play = new Button(), install = new Button();
    readonly ProgressBar progress = new ProgressBar();
    CancellationTokenSource pending;
    readonly Color yellow = Color.FromArgb(255, 217, 130);
    readonly Color ink = Color.FromArgb(10, 27, 37);

    internal UpdateWindow(Install current, Release next)
    {
        Text = "드래곤 레이스";
        Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        StartPosition = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        MinimizeBox = true;
        BackColor = ink;
        ForeColor = Color.White;
        Font = new Font("Malgun Gothic", 10);
        ClientSize = new Size(474, 239);
        AutoScaleDimensions = new SizeF(96, 96);
        AutoScaleMode = AutoScaleMode.Dpi;
        status.ForeColor = yellow;
        status.Text = "DRAGON RACE     /     WINDOWS";
        status.Font = new Font(Font.FontFamily, 9, FontStyle.Bold);
        headline.Text = "새 버전이 준비됐어요";
        headline.Font = new Font(Font.FontFamily, 17, FontStyle.Bold);
        detail.ForeColor = Color.FromArgb(202, 221, 228);
        detail.Text = "현재 " + current.Version.Split('-')[2] + "   →   최신 " + next.Tag.Split('-')[2]
            + "     ·     " + Math.Ceiling(next.Size / 1e6).ToString(CultureInfo.InvariantCulture)
            + " MB\n기록과 별, 고스트는 그대로 유지돼요.";
        play.Text = "지금 플레이";
        install.Text = "업데이트 후 시작";
        foreach (var b in new[] { play, install }) {
            b.FlatStyle = FlatStyle.Flat;
            b.FlatAppearance.BorderSize = 0;
            b.Cursor = Cursors.Hand;
            b.Font = new Font(Font, FontStyle.Bold);
        }
        play.BackColor = Color.FromArgb(33, 57, 69);
        install.BackColor = yellow;
        install.ForeColor = ink;
        status.SetBounds(26, 19, 426, 23);
        headline.SetBounds(24, 48, 426, 41);
        detail.SetBounds(26, 94, 426, 51);
        progress.SetBounds(29, 147, 415, 7);
        progress.Visible = false;
        play.SetBounds(29, 170, 170, 45);
        install.SetBounds(211, 170, 233, 45);
        Controls.AddRange(new Control[] { status, headline, detail, progress, play, install });
        AcceptButton = install;
        CancelButton = play;
        play.Click += delegate {
            if (pending != null) pending.Cancel();
            else DialogResult = DialogResult.Cancel;
        };
        FormClosing += (s, e) => {
            if (pending == null) return;
            e.Cancel = true;
            pending.Cancel();
        };
        install.Click += async delegate {
            pending = new CancellationTokenSource();
            install.Enabled = false;
            play.Text = "취소하고 플레이";
            progress.Visible = true;
            progress.Value = 0;
            headline.Text = "업데이트 중";
            detail.Text = "게임 파일을 받고 있어요.";
            var outcome = DialogResult.None;
            var bar = new Progress<int>(value => {
                if (pending == null) return;
                progress.Value = value;
                detail.Text = value == 100 ? "파일을 확인하고 있어요." : "다운로드  " + value + "%";
            });
            try {
                await Task.Run(() => Launcher.Prepare(current, next, bar, pending.Token));
                outcome = pending.IsCancellationRequested ? DialogResult.Cancel : DialogResult.OK;
            } catch (Exception) {
                if (pending.IsCancellationRequested) outcome = DialogResult.Cancel;
                else {
                    headline.Text = "업데이트를 마치지 못했어요";
                    detail.Text = "연결과 저장 공간을 확인하고 다시 시도해 주세요.\n기존 버전으로도 플레이할 수 있어요.";
                    progress.Visible = false;
                    play.Text = "지금 플레이";
                    install.Text = "다시 시도";
                    install.Enabled = true;
                }
            } finally {
                pending.Dispose();
                pending = null;
                if (outcome != DialogResult.OK) {
                    try { current.Discard(); } catch (IOException) { } catch (UnauthorizedAccessException) { }
                }
            }
            DialogResult = outcome;
        };
    }
}
