///
/// @file
/// @brief - System/Device Interface
///
package com.gnii.keforth;

import static android.content.Context.*;

/// file loader & IO
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

import android.util.Log;
import android.view.View;
import android.annotation.SuppressLint;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.provider.DocumentsContract;
import android.widget.ProgressBar;

/// sensor
import android.hardware.SensorManager;
import android.hardware.Sensor;

import androidx.appcompat.app.AppCompatActivity;
import com.gnii.keforth.JavaCallback.PostType;
import com.gnii.keforth.ui.*;

public class Esystem {
    private static final String TAG = "Esystem";
    static final int OP_DIR_ACCESS = 11;

    private static final String DEFAULT_PICKER_URI =
        "content://com.android.externalstorage.documents/document/primary%3ADownload%2F";

    private final MainActivity  main;
    private final SensorManager smgr;
    private final ProgressBar   pb;     ///< progress bar (loading Forth script)

    public  final InputHandler  in;
    public  final OutputHandler out;

    public Esystem(MainActivity main, InputHandler in, OutputHandler out, ProgressBar pb) {
        this.main = main;
        this.smgr = (SensorManager)main.getSystemService(SENSOR_SERVICE);
        this.pb   = pb;
        this.in   = in;
        this.out  = out;
    }

    public String getDefaultDir() {
        File dir = main.getExternalFilesDir(null);
        return (dir != null) ? dir.getAbsolutePath() : main.getFilesDir().getAbsolutePath();
    }

    public void initAssets() {
        File outDir = new File(getDefaultDir());
        if (!outDir.exists()) outDir.mkdirs();

        try {
            String[] files = main.getAssets().list("forth");
            if (files == null) return;

            for (String name : files) {
                File outFile = new File(outDir, name);
                if (outFile.exists()) continue;

                try (InputStream is = main.getAssets().open("forth/" + name);
                     FileOutputStream fos = new FileOutputStream(outFile)) {
                    byte[] buf = new byte[4096];
                    int n;
                    while ((n = is.read(buf)) != -1) {
                        fos.write(buf, 0, n);
                    }
                    Log.d(TAG, "Unpacked asset: " + outFile.getAbsolutePath());
                }
            }
        } catch (Exception e) {
            Log.e(TAG, "initAssets failed", e);
        }
    }

    public String sensorList() {
        StringBuilder sb = new StringBuilder();
        for (Sensor s : smgr.getSensorList(Sensor.TYPE_ALL)) {
            sb.append(s.getType()).append("> ")
              .append(s.getName()).append(" [")
              .append(s.getMinDelay()/1000).append(" ms, R=")
              .append(s.getMaximumRange()).append("]\n");
        }
        return sb.toString();
    }

    @SuppressLint("InlinedApi")
    public void findFile(String uriStr) {
        Intent nt = new Intent(Intent.ACTION_OPEN_DOCUMENT);

        nt.addCategory(Intent.CATEGORY_OPENABLE);
        nt.setType("*/*");

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Uri initialUri = (uriStr != null && uriStr.startsWith("content://"))
                ? Uri.parse(uriStr)
                : Uri.parse(DEFAULT_PICKER_URI);
            nt.putExtra(DocumentsContract.EXTRA_INITIAL_URI, initialUri);
        }
        if (nt.resolveActivity(main.getPackageManager()) == null) {
            out.debug("resolve ACTION_OPEN_DOCUMENT failed\n");
            return;
        }
        main.startActivityForResult(Intent.createChooser(nt, "Choose file"), OP_DIR_ACCESS);
    }

    private void runLoader(Uri uri) {
        main.runOnUiThread(() -> {
            Log.d(TAG, "load: " + uri);
            out.debug("load " + uri + "\n");
            pb.setVisibility(View.VISIBLE);
            new FileLoader(main.getApplication(),
                new FileLoader.AsyncResponse() {
                    @Override
                    public void fileLineRead(String cmd) {
                        main.onPost(PostType.FORTH, cmd);
                    }

                    @Override
                    public void fileLoadFinish(String fname) {
                        pb.setVisibility(View.GONE);
                    }
                }).execute(uri);
        });
    }

    public void loadFile(int rst, Intent data) {
        if (rst != AppCompatActivity.RESULT_OK) {
            out.debug("findFile cancelled\n");
            return;
        }
        if (data == null || data.getData() == null) {
            out.debug("Uri not found\n");
            return;
        }
        runLoader(data.getData());
    }

    public void downloadFile(String urlStr, String filename, boolean autoLoad) {
        new Thread(() -> {
            try {
                URL url = new URL(urlStr);
                HttpURLConnection conn = (HttpURLConnection) url.openConnection();
                conn.setConnectTimeout(5000);
                conn.setReadTimeout(10000);
                conn.connect();

                if (conn.getResponseCode() != HttpURLConnection.HTTP_OK) {
                    int code = conn.getResponseCode();
                    main.runOnUiThread(() -> out.debug("HTTP error: " + code + "\n"));
                    return;
                }

                String clean = filename.trim().replaceAll("^'|'$", "");
                File outFile = clean.startsWith("/")
                    ? new File(clean)
                    : new File(getDefaultDir(), clean);

                try (InputStream is = conn.getInputStream();
                     FileOutputStream fos = new FileOutputStream(outFile)) {
                    byte[] buf = new byte[4096];
                    int n;
                    while ((n = is.read(buf)) != -1) {
                        fos.write(buf, 0, n);
                    }
                }

                main.runOnUiThread(() -> {
                    Log.d(TAG, "Saved: " + outFile.getAbsolutePath());
                    out.debug("Saved: " + outFile.getAbsolutePath() + "\n");
                    if (autoLoad) {
                        runLoader(Uri.fromFile(outFile));
                    }
                });
            } catch (Exception e) {
                Log.e(TAG, "Download failed", e);
                main.runOnUiThread(() -> out.debug("Download failed: " + e.getMessage() + "\n"));
            }
        }).start();
    }
}
