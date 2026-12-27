///
/// @file
/// @brief - Turtle Graphic Clean View Layer
///
/// * Logo2 becomes a thin orchestration layer
/// * Simply executes commands and triggers redraws
/// * Much easier to understand and maintain
///
/// With the following benefits
/// * Testability: can unit test Engine without any Android context
/// * Performance: Commands can be batched and optimized
/// * Debugging: can log/inspect the command stream
/// * Multiple Backends: Easy to add SVG export, printing, or other renderers
/// * State Management: Clear separation between logical state and visual state
///
package com.gnii.keforth.logo;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Rect;
import android.view.View;

import androidx.annotation.NonNull;


public class Logo2 extends View {
    private Bitmap        sfc;                     ///< bitmap for path surface
    private Bitmap        eve;                     ///< bitmap for turtle cursor
    private Bitmap        raw;                     ///< bitmap for direct JNI pixels
    private Engine        core;                    ///< Logo logic
    private Blip          blip;                    ///< Renderer

    private final Rect    dstRect  = new Rect();   ///< scaled target rect for raw bitmap
    private final Paint   rawPaint = new Paint();  ///< crisp nearest-neighbor scaling

    public int nx = 0;

    public Logo2(Context context) {
        super(context);
        rawPaint.setFilterBitmap(false);           ///< keep sharp pixels when scaling up
    }
    
    public void reset(int w, int h) {
        if (w <= 0 || h <= 0) return;
        
        /// Initialize engine (state) and turtle (views)
        core = new Engine(w, h);

        Engine.State st = core.getState();
        
        sfc  = Bitmap.createBitmap(st.w, st.h, Bitmap.Config.ARGB_8888);
        eve  = Bitmap.createBitmap(st.w, st.h, Bitmap.Config.ARGB_8888);
        blip = new AndroidBlip(sfc, eve);
        
        blip.init(st.w, st.h, st.fg, st.pw, st.ts);

        nx++;

        execute("cs", "0", "0");
    }

    private void updateDstRect() {
        if (raw == null || getWidth() <= 0 || getHeight() <= 0) return;
        dstRect.set(0, 0, getWidth(), getHeight());
    }
    
    @Override
    protected void onSizeChanged(int w, int h, int w0, int h0) {
        super.onSizeChanged(w, h, w0, h0);
        reset(w, h);
        updateDstRect();
    }

    public void setBitmap(Bitmap bmp) {
        this.raw = bmp;
        updateDstRect();
        postInvalidate();
    }

    @Override
    protected void onDraw(@NonNull Canvas canvas) {
        super.onDraw(canvas);
        if (raw != null) canvas.drawBitmap(raw, null, dstRect, rawPaint);
        if (sfc != null) canvas.drawBitmap(sfc, 0, 0, null);
        if (eve != null) canvas.drawBitmap(eve, 0, 0, null);
    }
    
    public String to_s() {
        return core != null ? core.getState().toString() : "na";
    }
    
    private void doLogo() {
        if (blip == null) return;
        
        for (Engine.Op op : core.getOps()) {  /// dispatch command from queue
            op.exec(blip);
        }
        core.clearOps();                      /// clear command queue
        
        Engine.State st = core.getState();    /// redraw turtle if visible
        
        blip.draw(st.x, st.y, st.d, st.fg, st.show==1);
        
        invalidate();
    }
    
    public boolean execute(String op, String v1, String v2) {
        if (core == null) return false;

        if ("cs".equals(op) && raw != null) {
            raw.eraseColor(Color.TRANSPARENT);
        }

        boolean t = core.step(op, v1, v2);
        if (t) doLogo();
        return t;
    }
}
