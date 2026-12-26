///
/// @file
/// @brief - load file from content resolver into app default directory (base_dir)
///
package com.gnii.keforth.ui;

import java.lang.ref.WeakReference;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.BufferedOutputStream;
import java.io.FileOutputStream;
import java.io.InputStreamReader;
import java.io.BufferedReader;
import java.io.File;
import java.nio.charset.StandardCharsets;

import android.os.AsyncTask;
import android.content.Context;
import android.content.ContentResolver;
import android.net.Uri;
import android.database.Cursor;
import android.provider.OpenableColumns;

import androidx.annotation.NonNull;

public class FileLoader extends AsyncTask<Uri, Void, String> {
    private final WeakReference<Context> ref;
    public AsyncResponse                 callback;

    public interface AsyncResponse {
        void fileLineRead(String cmd);
        void fileLoadFinish(String result);
    }

    public FileLoader(Context ctx, AsyncResponse cb) {
        ref      = new WeakReference<>(ctx);
        callback = cb;
    }

    @Override
    protected void onPreExecute() {
        super.onPreExecute();
    }

    @Override
    protected void onPostExecute(String rst) {
        callback.fileLoadFinish(rst);
        super.onPostExecute(rst);
    }

    @Override
    protected String doInBackground(@NonNull Uri... uris) {
        Context ctx = ref.get();
        if (ctx == null || uris.length == 0) return null;

        ContentResolver rsvr = ctx.getContentResolver();
        Uri uri = uris[0];

        try {
            String fname = null;

            try (Cursor cursor = rsvr.query(uri, null, null, null, null)) {
                if (cursor != null && cursor.moveToFirst()) {
                    int idx = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME);
                    if (idx != -1) {
                        fname = cursor.getString(idx);
                    }
                }
            }

            if (fname == null) {
                fname = uri.getLastPathSegment();
            }
            if (fname == null) {
                fname = "script.fs";
            }
            fname = fname.replace("..", "_");

            File dir = ctx.getExternalFilesDir(null);
            if (dir == null) dir = ctx.getFilesDir();
            if (!dir.exists()) dir.mkdirs();

            try (InputStream ins = rsvr.openInputStream(uri);
                 OutputStream out = new BufferedOutputStream(
                     new FileOutputStream(new File(dir, fname)))) {
                if (ins == null) return null;
                copyTo(ins, out);
            }

            return fname;
        } catch (Exception e) {
            e.printStackTrace();
        }
        return null;
    }

    private int copyTo(InputStream ins, OutputStream out) {
        int len = 0;
        try (BufferedReader r = new BufferedReader(
                new InputStreamReader(ins, StandardCharsets.UTF_8))) {
            String line;
            while ((line = r.readLine()) != null) {
                callback.fileLineRead(line);
                out.write(line.getBytes(StandardCharsets.UTF_8));
                out.write('\n');
                len += line.length();
            }
            out.flush();
        } catch (Exception e) {
            e.printStackTrace();
        }
        return len;
    }
}
