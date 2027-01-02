"""Drive the Android Channel with a deterministic clock and delayed callback."""
from pathlib import Path
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[1] / 'android/src/ti/game/engine/GamepadController.java').read_text()
constants = '\n'.join(line for line in source.splitlines() if 'private static final' in line and 'AXIS_' in line)
channel = source[source.index('private final class Channel'):source.index('private final class DeviceState')]
fixture = """
class ReleaseTest {
    static class SystemClock { static long uptimeMillis() { return 100; } }
    static class KrollDict extends java.util.HashMap<String, Object> {}
    final ReleaseTest handler = this, viewProxy = this;
    Runnable pending;
    int events;
    KrollDict last;
    boolean hasListeners(String event) { return true; }
    void fireEvent(String event, KrollDict data) { events++; last = data; }
    void postDelayed(Runnable task, long wait) { pending = task; }
    void removeCallbacks(Runnable task) { if (pending == task) pending = null; }

    void check(boolean stick) {
        Channel axis = new Channel(1, stick ? "stick" : "trigger", stick ? "left" : "l2", stick);
        axis.update(.004f, 0);
        if (events != 0) throw new AssertionError("noise from rest");
        axis.update(.8f, 0);
        axis.update(.005f, 0);
        if (events != 1 || pending == null) throw new AssertionError("missing throttle");
        axis.update(0, 0);
        if (events != 2 || pending != null || !Float.valueOf(0).equals(last.get(stick ? "x" : "value")))
            throw new AssertionError("release suppressed");
        if (stick) {
            axis.update(.7f, .005f);
            axis.update(.7f, 0);
            if (events != 4 || !Float.valueOf(0).equals(last.get("y")))
                throw new AssertionError("second axis still held");
        }
    }
    public static void main(String[] args) {
        new ReleaseTest().check(true);
        new ReleaseTest().check(false);
    }
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp) / 'ReleaseTest.java'
    path.write_text(fixture + constants + '\n' + channel + '}')
    subprocess.run(['java', str(path)], check=True)
