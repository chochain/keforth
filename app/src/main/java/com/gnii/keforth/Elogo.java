///
/// @file
/// @brief - Logo command processor
///
package com.gnii.keforth;

import android.graphics.Bitmap;
import android.graphics.Color;
import android.view.ViewGroup;
import android.widget.LinearLayout.LayoutParams;

import com.gnii.keforth.logo.*;

public class Elogo {                                        
    final private Logo2 logo;                                ///< Logo proxy
    private Bitmap bmp;
    
    public Elogo(ViewGroup vgrp) {
        this.logo = new Logo2(vgrp.getContext());
//        this.logo = new Logo1(vgrp.getContext());
        
        LayoutParams p = new LayoutParams(
            LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT
        );
        logo.setLayoutParams(p);
        
        vgrp.addView(logo);                                  ///< dynamic view
    }

    public String status() {
        return logo.to_s() + " n="+logo.nx;
    }

    public void process(String[] ops) {
        int n = ops.length;
        if (n < 2) return;
        String op = ops[1];

        if ("raw".equals(op) && n >= 4) {
            int w = Integer.parseInt(ops[2]);
            int h = Integer.parseInt(ops[3]);
            if (bmp == null || bmp.getWidth() != w || bmp.getHeight() != h) {
                bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
                logo.setBitmap(bmp);
            } else {
                bmp.eraseColor(Color.TRANSPARENT);
                logo.postInvalidate();
            }
            return;
        }
        String v1 = n > 2 ? ops[2] : "0";
        String v2 = n > 3 ? ops[3] : "0";
        
        logo.execute(op, v1, v2);
    }

    public void blitRow(int y, int[] pixels) {
        if (bmp == null || y < 0 || y >= bmp.getHeight()) return;
        int w = Math.min(pixels.length, bmp.getWidth());
        bmp.setPixels(pixels, 0, w, 0, y, w, 1);
        logo.postInvalidate();     // Safe to call directly from Eforth background thread!
    }
}
