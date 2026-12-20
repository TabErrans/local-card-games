package org.localcards.play;

import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;
import org.godotengine.godot.Godot;
import org.godotengine.godot.plugin.GodotPlugin;
import org.godotengine.godot.plugin.UsedByGodot;
import org.json.JSONObject;
import android.content.ClipData;
import android.content.Intent;
import android.net.Uri;
import android.widget.Toast;
import androidx.core.content.FileProvider;
import java.io.File;
import java.io.IOException;

/** Calls the embedded engine in-process. No sockets, server or network. */
public class LocalPython extends GodotPlugin {
    public LocalPython(Godot godot) { super(godot); }
    @Override public String getPluginName() { return "LocalPython"; }

    @UsedByGodot public synchronized String request(String game, String payload) {
        try {
            if (!Python.isStarted()) Python.start(new AndroidPlatform(getActivity()));
            return Python.getInstance().getModule("mobile_bootstrap").callAttr(
                "request", getActivity().getFilesDir().getAbsolutePath(), game, payload).toString();
        } catch (Exception error) {
            return "{\"error\":" + JSONObject.quote(error.toString()) + "}";
        }
    }

    private File historyFile(String path) throws IOException {
        File file = new File(path).getCanonicalFile();
        File directory = new File(getActivity().getFilesDir(), "cards/games/shithead/exports").getCanonicalFile();
        if (!directory.equals(file.getParentFile()) || !file.isFile() || !file.getName().endsWith(".json")) {
            throw new IOException("Invalid history export file");
        }
        return file;
    }

    @UsedByGodot public String save_history(String path) {
        try {
            File file = historyFile(path);
            MainActivity activity = (MainActivity) getActivity();
            activity.runOnUiThread(() -> activity.saveHistoryCopy(file));
            return "";
        } catch (Exception error) { return error.toString(); }
    }

    @UsedByGodot public String history_save_status() {
        return ((MainActivity) getActivity()).historySaveStatus();
    }

    @UsedByGodot public String share_history(String path) {
        try {
            File file = historyFile(path);
            Uri uri = FileProvider.getUriForFile(getActivity(), getActivity().getPackageName() + ".exports", file);
            Intent send = new Intent(Intent.ACTION_SEND).setType("application/json");
            send.putExtra(Intent.EXTRA_STREAM, uri);
            send.setClipData(ClipData.newRawUri("history", uri));
            send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            getActivity().runOnUiThread(() -> {
                try { getActivity().startActivity(Intent.createChooser(send, null)); }
                catch (Exception error) { Toast.makeText(getActivity(), error.toString(), Toast.LENGTH_LONG).show(); }
            });
            return "";
        } catch (Exception error) { return error.toString(); }
    }
}
