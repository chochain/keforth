import matplotlib
matplotlib.use("QtAgg")
import numpy as np
import matplotlib.pyplot as plt

WIDTH  = 800
HEIGHT = 600
ITER   = 200

def compute_mandelbrot(xmin, xmax, ymin, ymax, width=WIDTH, height=HEIGHT, max_iter=ITER):
    x = np.linspace(xmin, xmax, width, dtype=np.float64)
    y = np.linspace(ymin, ymax, height, dtype=np.float64)
    c = x[np.newaxis, :] + 1j * y[:, np.newaxis]

    z = np.zeros_like(c)
    iters = np.zeros(c.shape, dtype=np.int32)
    mask = np.ones(c.shape, dtype=bool)

    for i in range(max_iter):
        z[mask] = z[mask] * z[mask] + c[mask]
        escaped = np.abs(z) > 2.0
        newly_escaped = escaped & mask
        iters[newly_escaped] = i + 1
        mask &= ~escaped
        if not mask.any():
            break

    return iters

fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
xmin, xmax, ymin, ymax = -2.0, 1.0, -1.2, 1.2
img = ax.imshow(
    compute_mandelbrot(xmin, xmax, ymin, ymax),
    extent=[xmin, xmax, ymin, ymax],
    cmap="inferno",
    origin="lower",
    aspect="auto",
)
plt.colorbar(img, ax=ax, label="Iterations")
ax.set_title("Mandelbrot Set (Use Toolbar Magnifying Glass to Zoom)")
ax.set_xlabel("Re(c)")
ax.set_ylabel("Im(c)")

# Guard flag to prevent recursive redraw loops
updating = False

def on_bounds_change(event_ax):
    global updating
    if updating:
        return
    updating = True
    try:
        x0, x1 = event_ax.get_xlim()
        y0, y1 = event_ax.get_ylim()

        # Increase iteration depth automatically as you zoom in
        zoom_factor = 3.0 / max(abs(x1 - x0), 1e-15)
        dynamic_iter = int(ITER + 50 * np.log10(max(zoom_factor, 1.0)))

        data = compute_mandelbrot(x0, x1, y0, y1, max_iter=dynamic_iter)
        img.set_data(data)
        img.set_extent([x0, x1, y0, y1])
        img.set_clim(vmin=0, vmax=dynamic_iter)
        fig.canvas.draw_idle()
    finally:
        updating = False

ax.callbacks.connect("xlim_changed", on_bounds_change)
ax.callbacks.connect("ylim_changed", on_bounds_change)

plt.tight_layout()
plt.show()
