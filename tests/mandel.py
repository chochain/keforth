import struct
import sys
import time
from PyQt5.QtCore import Qt, QRect, QPoint, QThread, pyqtSignal
from PyQt5.QtGui import QImage, QPainter, QPen, QColor
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QStatusBar

WIDTH  = 512
HEIGHT = 512 
ITER   = 200

import colorsys

def build_palette_hsv(max_iter):
    """Precompute 32-bit ARGB integers (0xFFRRGGBB) across a smooth full HSV spectrum."""
    palette = [0xFF000000] * (max_iter + 1)
    for i in range(1, max_iter):
        # Hue cycles smoothly across 0.0 -> 1.0 (use 0.67 start for deep blue outer background)
        h = (0.60 + 1.6 * (i / max_iter)) % 1.0      # 1.6 cycle, starting at 0.67 blue hue
        s = 0.85                                     # less saturation
        v = 0.8                                      # less bright 
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        palette[i] = (
            0xFF000000
            | (int(r * 255) << 16)
            | (int(g * 255) << 8)
            | int(b * 255)
        )
    palette[max_iter] = 0xFF000000  # Interior of Mandelbrot set stays black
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
        dx = (self.xmax - self.xmin) / WIDTH
        dy = (self.ymax - self.ymin) / HEIGHT
        max_iter = self.max_iter
        xmin = self.xmin
        packer = struct.Struct(f"<{WIDTH}I")  # Pack row of uint32 ARGB pixels

        row_pixels = [0] * WIDTH

        for y in range(HEIGHT):
            if self._cancel:
                return

            cy = self.ymin + y * dy
            for x in range(WIDTH):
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

            # Emit raw row bytes (equivalent to onNativeBlit(y, pixels))
            self.row_ready.emit(y, packer.pack(*row_pixels))

        if not self._cancel:
            self.finished_render.emit(time.perf_counter() - t0)


class MandelbrotCanvas(QWidget):
    def __init__(self, status_bar):
        super().__init__()
        self.status_bar = status_bar
        self.setFixedSize(WIDTH, HEIGHT)

        self.xmin, self.xmax = -2.5, 1.0
        self.ymin, self.ymax = -1.5, 1.5
#        self.xmin, self.xmax = -0.75-0.22, -0.75+0.22
#        self.ymin, self.ymax = 0.125-0.22,0.125+0.22
        self.max_iter = ITER

        self.image = QImage(WIDTH, HEIGHT, QImage.Format_ARGB32)
        self.image.fill(QColor(24, 24, 24))

        self.drag_start = None
        self.drag_end = None
        self.worker = None

        self.start_render()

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
        # Copy row bytes directly into QImage scanline buffer
        ptr = self.image.scanLine(y)
        ptr.setsize(WIDTH * 4)
        ptr[:] = row_bytes
        self.update(0, y, WIDTH, 1)  # Repaint dirty scanline

        if y % 16 == 0:
            elapsed = time.perf_counter() - self.t0
            self.status_bar.showMessage(f"Rendering row {y}/{HEIGHT}... ({elapsed:.2f}s)")

    def on_finished(self, elapsed):
        self.status_bar.showMessage(
            f"Done in {elapsed:.2f}s | iter={self.max_iter} | "
            f"Re:[{self.xmin:.6g}, {self.xmax:.6g}] Im:[{self.ymin:.6g}, {self.ymax:.6g}]"
        )

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawImage(0, 0, self.image)

        if self.drag_start and self.drag_end:
            painter.setPen(QPen(Qt.white, 1, Qt.DashLine))
            rect = QRect(self.drag_start, self.drag_end).normalized()
            painter.drawRect(rect)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_start = event.pos()
            self.drag_end = event.pos()
        elif event.button() == Qt.RightButton:
            self.xmin, self.xmax = -2.5, 1.5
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

            dx = (self.xmax - self.xmin) / WIDTH
            dy = (self.ymax - self.ymin) / HEIGHT

            left = max(0, rect.left())
            right = min(WIDTH, rect.right())
            top = max(0, rect.top())
            bottom = min(HEIGHT, rect.bottom())

            span_x = (right - left) * dx
            span_y = span_x * (HEIGHT / WIDTH)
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
        self.setWindowTitle("PyQt5 Line-by-Line Mandelbrot (Drag to Zoom, Right-Click to Reset)")
        status = QStatusBar()
        self.setStatusBar(status)
        self.setCentralWidget(MandelbrotCanvas(status))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
