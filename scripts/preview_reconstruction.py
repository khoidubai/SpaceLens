"""Software-render a small inspection overview, not a mobile viewer."""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reconstruction", type=Path, required=True)
    args = parser.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from PIL import Image

    root = args.reconstruction
    points = np.load(root / "pointmap.npy", allow_pickle=False)
    mask = np.load(root / "geometry_mask.npy", allow_pickle=False)
    rgb = np.array(Image.open(root / "input_rgb.png"))
    vertices, colors = points[mask], rgb[mask]
    selection = np.linspace(0, len(vertices)-1, min(15000, len(vertices)), dtype=int)
    vertices = vertices[selection] * [1, -1, -1]
    colors = colors[selection] / 255
    figure = plt.figure(figsize=(15, 5))
    figure.subplots_adjust(top=.83, bottom=.12, left=.01, right=.97, wspace=.1)
    image_axis = figure.add_subplot(131)
    image_axis.imshow(rgb)
    image_axis.set_title("Official indoor RGB sample")
    image_axis.axis("off")
    depth_axis = figure.add_subplot(132)
    depth_axis.imshow(Image.open(root / "depth_preview.png"))
    depth_axis.set_title("Estimated depth (near = bright)")
    depth_axis.axis("off")
    view = figure.add_subplot(133, projection="3d")
    view.scatter(vertices[:, 0], vertices[:, 2], vertices[:, 1], c=colors, s=.4)
    view.set_xlabel("X right / m")
    view.set_ylabel("Z backward / m")
    view.set_zlabel("Y up / m")
    view.set_box_aspect(np.ptp(vertices[:, [0, 2, 1]], axis=0))
    view.view_init(elev=15, azim=-55)
    view.set_title("Visible surface only\nModel-estimated scale", fontsize=11, pad=10)
    figure.savefig(root / "overview.png", dpi=150)
    plt.close(figure)
    print("Saved inspection overview.png")


if __name__ == "__main__":
    main()
