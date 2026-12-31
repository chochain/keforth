import colorsys
import struct
import sys
import time
from PyQt5.QtCore import Qt, QRect, QThread, pyqtSignal
from PyQt5.QtGui import QImage, QPainter, QPen, QColor
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QLabel, QVBoxLayout

BUF_W  = 512
BUF_H  = 512
DISP_W = 538      # Matches 1008px Logo2 scaled by 576/1080 in scrcpy -m 1024
DISP_H = 538
ITER   = 256
F2I    = 0x1000000  # 8.24 fixed-point scale (1.0 = $1000000)


def fmt_hex24(val):
    """Format a float into 8.24 fixed-point Forth hex (e.g. -$C00000 or $200000)."""
    iv = int(round(val * F2I))
    return f"-${-iv:X}" if iv < 0 else f"${iv:X}"


def build_palette_hsv(max_iter):
    """Precompute 32-bit ARGB integers (0xFFRRGGBB) matching mandel.fs HSV table."""
    palette = [0xFF000000] * (max_iter + 1)
    for i in range(1, max_iter):
        h = (0.60 + 1.6 * (i / max_iter)) % 1.0
        s = 0.85
        v = 0.80
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        palette[i] = (
            0xFF000000
            | (int(r * 255) << 16)
            | (int(g * 255) << 8)
            | int(b * 255)
        )
    palette[max_iter] = 0xFF000000
    return palette


def build_palette_argb(max_iter):
    """Precompute 32-bit ARGB integers (0xFFRRGGBB) matching Android ARGB_8888."""
    palette = [0xFF000000] * (max_iter + 1)
    for i in range(1, max_iter + 1):
        t = i / max_iter
        r = int(min(255, 255 * (5.0 * t) ** 0.8))
        g = int(min(255, 255 * ((1.6 * t) ** 1.4)))
        b = int(min(255, 255 * (0.5 + 0.5 * (1.0 - t)) * (t ** 0.5) * 0.9))
        palette[i] = 0xFF000000 | (r << 16) | (g << 8) | b
    palette[max_iter] = 0xFF000000
    return palette


def build_palette_forth(max_iter):
    """Exact match for Forth mandel.fs color word (0xFFRRGGBB)."""
    palette = [0xFF000000] * (max_iter + 1)
    for i in range(max_iter):
        r = (i * 11) & 255
        g = (i * 19) & 255
        b = (i * 32) & 255
        palette[i] = 0xFF000000 | (r << 16) | (g << 8) | b
    palette[max_iter] = 0xFF000000
    return palette


class RenderWorker(QThread):
    """Background thread computing one scanline at a time (mirrors Eforth thread)."""
    row_ready = pyqtSignal(int, bytes)
    finished_render = pyqtSignal(float)

    def __init__(self, xmin, xmax, ymin, ymax, max_iter):
        super().__init__()
        self.xmin = xmin
        self.xmax = xmax
        self.ymin = ymin
        self.ymax = ymax
        self.max_iter = max_iter
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        t0 = time.perf_counter()
        palette = build_palette_hsv(self.max_iter)
        dx = (self.xmax - self.xmin) / BUF_W
        dy = (self.ymax - self.ymin) / BUF_H
        max_iter = self.max_iter
        xmin = self.xmin
        packer = struct.Struct(f"<{BUF_W}I")

        row_pixels = [0] * BUF_W

        for y in range(BUF_H):
            if self._cancel:
                return

            cy = self.ymin + y * dy
            for x in range(BUF_W):
                cx = xmin + x * dx
                zx = 0.0
                zy = 0.0
                it = 0
                while it < max_iter:
                    zx2 = zx * zx
                    zy2 = zy * zy
                    if zx2 + zy2 > 4.0:
                        break
                    zy = 2.0 * zx * zy + cy
                    zx = zx2 - zy2 + cx
                    it += 1
                row_pixels[x] = palette[it]

            self.row_ready.emit(y, packer.pack(*row_pixels))

        if not self._cancel:
            self.finished_render.emit(time.perf_counter() - t0)


class MandelbrotCanvas(QWidget):
    def __init__(self, status_row1, status_row2):
        super().__init__()
        self.status_row1 = status_row1
        self.status_row2 = status_row2
        self.setFixedSize(DISP_W, DISP_H)

        # Reset     Re[-2.50000,  1.000000] Im[-1.500000, 1.500000]
        # Manjushri Re[-1.02974, -0.951673] Im[-0.315056,-0.236989]

        self.xmin, self.xmax = -2.5, 1.0
        self.ymin, self.ymax = -1.5, 1.5
        self.max_iter = ITER

        self.image = QImage(BUF_W, BUF_H, QImage.Format_ARGB32)
        self.image.fill(QColor(24, 24, 24))

        self.drag_start = None
        self.drag_end = None
        self.worker = None

        self.update_hex_row()
        self.start_render()

    def update_hex_row(self):
        cx = (self.xmin + self.xmax) * 0.5
        cy = (self.ymin + self.ymax) * 0.5
        span = self.xmax - self.xmin
        cmd = f"{fmt_hex24(cx)} {fmt_hex24(cy)} {fmt_hex24(span)} zoom"
        self.status_row2.setText(f"8.24 Hex: {cmd}")
        print(cmd)

    def start_render(self):
        if self.worker is not None and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait()

        self.image.fill(QColor(24, 24, 24))
        self.update()
        self.t0 = time.perf_counter()

        self.worker = RenderWorker(self.xmin, self.xmax, self.ymin, self.ymax, self.max_iter)
        self.worker.row_ready.connect(self.on_row_ready)
        self.worker.finished_render.connect(self.on_finished)
        self.worker.start()

    def on_row_ready(self, y, row_bytes):
        ptr = self.image.scanLine(y)
        ptr.setsize(BUF_W * 4)
        ptr[:] = row_bytes
        # Map buffer scanline y to scaled display dirty rect
        dy_disp = int(y * DISP_H / BUF_H)
        dh_disp = max(2, int(DISP_H / BUF_H) + 2)
        self.update(0, dy_disp, DISP_W, dh_disp)

        if y % 16 == 0:
            elapsed = time.perf_counter() - self.t0
            self.status_row1.setText(f"Rendering row {y}/{BUF_H}... ({elapsed:.2f}s)")

    def on_finished(self, elapsed):
        self.status_row1.setText(
            f"Done in {elapsed:.2f}s | iter={self.max_iter} | "
            f"Re:[{self.xmin:.6g}, {self.xmax:.6g}] Im:[{self.ymin:.6g}, {self.ymax:.6g}]"
        )
        self.update_hex_row()

    def paintEvent(self, event):
        painter = QPainter(self)
        # Scale 512x512 buffer cleanly to 538x538 widget (mirrors Logo2 dstRect)
        painter.drawImage(self.rect(), self.image)

        if self.drag_start and self.drag_end:
            painter.setPen(QPen(Qt.white, 1, Qt.DashLine))
            rect = QRect(self.drag_start, self.drag_end).normalized()
            painter.drawRect(rect)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_start = event.pos()
            self.drag_end = event.pos()
        elif event.button() == Qt.RightButton:
            self.xmin, self.xmax = -2.5, 1.0
            self.ymin, self.ymax = -1.5, 1.5
            self.max_iter = ITER
            self.start_render()

    def mouseMoveEvent(self, event):
        if self.drag_start is not None:
            self.drag_end = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.drag_start is not None:
            rect = QRect(self.drag_start, event.pos()).normalized()
            self.drag_start = None
            self.drag_end = None
            self.update()

            if rect.width() < 5 or rect.height() < 5:
                return

            # Map display coordinates (DISP_W x DISP_H) back to complex plane
            dx = (self.xmax - self.xmin) / DISP_W
            dy = (self.ymax - self.ymin) / DISP_H

            left = max(0, rect.left())
            right = min(DISP_W, rect.right())
            top = max(0, rect.top())
            bottom = min(DISP_H, rect.bottom())

            span_x = (right - left) * dx
            span_y = span_x * (DISP_H / DISP_W)
            mid_y = self.ymin + ((top + bottom) * 0.5) * dy

            self.xmin = self.xmin + left * dx
            self.xmax = self.xmin + span_x
            self.ymin = mid_y - span_y * 0.5
            self.ymax = mid_y + span_y * 0.5

            self.max_iter = min(1000, int(self.max_iter * 1.15))
            self.start_render()

    def closeEvent(self, event):
        if self.worker is not None and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait()
        super().closeEvent(event)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt5 Mandelbrot (512x512 -> 538x538 scrcpy match)")

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 2)
        layout.setSpacing(1)

        row1 = QLabel()
        row2 = QLabel()
        for lbl in (row1, row2):
            lbl.setFixedHeight(18)
            lbl.setContentsMargins(6, 0, 6, 0)
            lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)

        canvas = MandelbrotCanvas(row1, row2)
        layout.addWidget(canvas)
        layout.addWidget(row1)
        layout.addWidget(row2)

        self.setCentralWidget(container)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
