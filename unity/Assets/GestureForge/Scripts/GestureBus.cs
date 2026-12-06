using System;
using System.Collections.Concurrent;
using System.IO;
using System.Net.WebSockets;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.InputSystem;

/// Single bridge between the Gesture Service (ws://localhost:8765, see contracts.md) and the game.
/// Unity code only listens to OnGesture / OnStatus; it never knows which source is active.
public class GestureBus : MonoBehaviour
{
    public static GestureBus Instance { get; private set; }

    public string url = "ws://localhost:8765";
    public float reconnectSeconds = 2f;

    [Header("Keyboard fallback (source = \"keyboard\")")]
    public bool keyboardFallback = true;
    public Key freezeKey = Key.Digit1;          // change these if they clash with the XR simulator
    public Key reverseGravityKey = Key.Digit2;
    public Key rewindKey = Key.Digit3;

    public event Action<string, float, string> OnGesture;   // name, confidence, source
    public event Action<string> OnStatus;                   // state

    public string State { get; private set; } = "disconnected";

    [Serializable] class Msg { public string type, name, source, state, detail; public float confidence; public double t; }
    [Serializable] class Cmd { public string type = "cmd", action, gesture; }

    const string DisconnectedJson = "{\"type\":\"status\",\"state\":\"disconnected\",\"detail\":\"no connection\"}";

    readonly ConcurrentQueue<string> inbox = new ConcurrentQueue<string>();
    readonly SemaphoreSlim sendLock = new SemaphoreSlim(1, 1);   // ClientWebSocket allows one send at a time
    volatile ClientWebSocket ws;
    CancellationTokenSource cts;

    void Awake() => Instance = this;

    void OnEnable()
    {
        cts = new CancellationTokenSource();
        var token = cts.Token;
        Task.Run(() => ReceiveLoop(token));   // background thread; never touches Unity API
    }

    void OnDisable()
    {
        cts.Cancel();
        cts.Dispose();
    }

    async Task ReceiveLoop(CancellationToken ct)
    {
        var buf = new byte[8192];
        while (!ct.IsCancellationRequested)
        {
            try
            {
                using (var sock = new ClientWebSocket())
                {
                    await sock.ConnectAsync(new Uri(url), ct);
                    ws = sock;
                    var msg = new MemoryStream();
                    while (sock.State == WebSocketState.Open)
                    {
                        var r = await sock.ReceiveAsync(new ArraySegment<byte>(buf), ct);
                        if (r.MessageType == WebSocketMessageType.Close) break;
                        msg.Write(buf, 0, r.Count);
                        if (!r.EndOfMessage) continue;
                        inbox.Enqueue(Encoding.UTF8.GetString(msg.ToArray()));
                        msg.SetLength(0);
                    }
                }
            }
            catch (OperationCanceledException) { return; }
            catch (Exception) { /* service not running / dropped: retry below */ }

            ws = null;
            inbox.Enqueue(DisconnectedJson);
            try { await Task.Delay(TimeSpan.FromSeconds(reconnectSeconds), ct); }
            catch (OperationCanceledException) { return; }
        }
    }

    void Update()
    {
        while (inbox.TryDequeue(out var json)) Dispatch(json);

        var kb = Keyboard.current;
        if (!keyboardFallback || kb == null) return;
        if (kb[freezeKey].wasPressedThisFrame) OnGesture?.Invoke("Freeze", 1f, "keyboard");
        if (kb[reverseGravityKey].wasPressedThisFrame) OnGesture?.Invoke("ReverseGravity", 1f, "keyboard");
        if (kb[rewindKey].wasPressedThisFrame) OnGesture?.Invoke("Rewind", 1f, "keyboard");
    }

    void Dispatch(string json)
    {
        Msg m;
        try { m = JsonUtility.FromJson<Msg>(json); }
        catch (ArgumentException) { Debug.LogWarning($"GestureBus: bad JSON ignored: {json}"); return; }

        switch (m.type)
        {
            case "gesture":
                OnGesture?.Invoke(m.name, m.confidence, m.source);
                break;
            case "status":
                if (m.state == State) return;   // reconnect attempts repeat "disconnected"; only report changes
                State = m.state;
                Debug.Log($"GestureBus: {m.state} ({m.detail})");
                OnStatus?.Invoke(m.state);
                break;
            default:
                // calib / eval arrive in Weeks 2-3; eval needs a parser that handles dicts (JsonUtility can't).
                break;
        }
    }

    /// Unity -> service, e.g. SendCmd("record", "Freeze"). Use "" for gesture when the action needs none.
    public async void SendCmd(string action, string gesture)
    {
        var sock = ws;
        if (sock == null || sock.State != WebSocketState.Open)
        {
            Debug.LogWarning($"GestureBus: not connected, dropped cmd {action} {gesture}");
            return;
        }
        var bytes = Encoding.UTF8.GetBytes(JsonUtility.ToJson(new Cmd { action = action, gesture = gesture }));
        await sendLock.WaitAsync();
        try { await sock.SendAsync(new ArraySegment<byte>(bytes), WebSocketMessageType.Text, true, CancellationToken.None); }
        catch (Exception e) { Debug.LogWarning($"GestureBus: send failed: {e.Message}"); }
        finally { sendLock.Release(); }
    }
}
