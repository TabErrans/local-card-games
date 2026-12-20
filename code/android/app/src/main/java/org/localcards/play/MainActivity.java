package org.localcards.play;

import android.os.Bundle;
import android.view.View;
import org.godotengine.godot.GodotActivity;
import android.content.Intent;
import java.io.File;
import java.io.FileInputStream;
import java.io.OutputStream;
import java.io.IOException;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.List;

public class MainActivity extends GodotActivity {
    private static final int SAVE_HISTORY = 7304;
    private File pendingHistory;
    private volatile String saveStatus = "{\"state\":\"idle\"}";

    @Override public List<String> getCommandLine() {
        List<String> arguments = new ArrayList<>(super.getCommandLine());
        if (getPackageName().endsWith(".ci") && getIntent().getBooleanExtra("cards_ci_smoke", false)) {
            arguments.add("--");
            arguments.add("--cards-ci-smoke");
        }
        return arguments;
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        if (state != null && state.getString("pendingHistory") != null) {
            pendingHistory = new File(state.getString("pendingHistory"));
        }
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
            View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    @Override public void onSaveInstanceState(Bundle state) {
        if (pendingHistory != null) state.putString("pendingHistory", pendingHistory.getAbsolutePath());
        super.onSaveInstanceState(state);
    }

    public String historySaveStatus() { return saveStatus; }

    public void saveHistoryCopy(File file) {
        if (pendingHistory != null) return;
        pendingHistory = file;
        saveStatus = "{\"state\":\"choosing\"}";
        Intent create = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        create.addCategory(Intent.CATEGORY_OPENABLE);
        create.setType("application/json");
        create.putExtra(Intent.EXTRA_TITLE, file.getName());
        try { startActivityForResult(create, SAVE_HISTORY); }
        catch (Exception error) {
            pendingHistory = null;
            saveStatus = "{\"state\":\"error\",\"error\":" + JSONObject.quote(error.toString()) + "}";
        }
    }

    @Override public void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != SAVE_HISTORY) return;
        File file = pendingHistory;
        pendingHistory = null;
        if (resultCode != RESULT_OK || data == null || data.getData() == null) {
            saveStatus = "{\"state\":\"cancelled\"}";
            return;
        }
        if (file == null) {
            saveStatus = "{\"state\":\"error\",\"error\":\"Please select Save again\"}";
            return;
        }
        saveStatus = "{\"state\":\"saving\"}";
        new Thread(() -> {
            try (FileInputStream input = new FileInputStream(file);
                 OutputStream output = getContentResolver().openOutputStream(data.getData())) {
                if (output == null) throw new IOException("Could not open destination");
                byte[] buffer = new byte[65536];
                int length;
                while ((length = input.read(buffer)) != -1) output.write(buffer, 0, length);
                output.flush();
                saveStatus = "{\"state\":\"saved\"}";
            } catch (Exception error) {
                saveStatus = "{\"state\":\"error\",\"error\":" + JSONObject.quote(error.toString()) + "}";
            }
        }, "cards-save-history").start();
    }
}
