
import os
import numpy as np
from osgeo import gdal

# Set paths
dataset_folder = "/Users/chrisarchibald/Desktop/GEOG 6805/Lab6/assignment1_train_Data"

image_folder = os.path.join(dataset_folder, "images")
label_folder = os.path.join(dataset_folder, "labels")

script_folder = os.path.dirname(os.path.abspath(__file__))

chipped_image_folder = os.path.join(script_folder, "chipped_image_folder")
chipped_label_folder = os.path.join(script_folder, "chipped_label_folder")

# Set chip size
chip_size = 128

os.makedirs(chipped_image_folder, exist_ok=True)
os.makedirs(chipped_label_folder, exist_ok=True)

# Chip an image and its label
def chip_image_and_label(image_path, label_path, chip_size):
    image = gdal.Open(image_path)
    label = gdal.Open(label_path)

    if image is None:
        raise FileNotFoundError(f"Cannot open image: {image_path}")

    if label is None:
        raise FileNotFoundError(f"Cannot open label: {label_path}")

    # Check dimensions
    if (
        image.RasterXSize != label.RasterXSize
        or image.RasterYSize != label.RasterYSize
    ):
        raise ValueError("Image and label dimensions do not match.")

    # Check geotransforms
    image_transform = image.GetGeoTransform()
    label_transform = label.GetGeoTransform()

    if not np.allclose(
        image_transform, label_transform, rtol=0, atol=1e-10
    ):
        raise ValueError("Image and label geotransforms do not match.")

    # Check coordinate systems
    if image.GetProjection() != label.GetProjection():
        raise ValueError("Image and label coordinate systems do not match.")

    width = image.RasterXSize
    height = image.RasterYSize

    image_name = os.path.splitext(
        os.path.basename(image_path)
    )[0]

    num_x_chips = width // chip_size
    num_y_chips = height // chip_size

    print(f"\nProcessing: {image_name}")
    print(f"Image size: {width} x {height}")
    print(f"Number of chips: {num_x_chips * num_y_chips}")

    # Create matching chips
    for x in range(num_x_chips):
        for y in range(num_y_chips):
            x_offset = x * chip_size
            y_offset = y * chip_size

            chip_name = f"{image_name}_{x}_{y}.tif"

            image_output = os.path.join(
                chipped_image_folder, chip_name
            )
            label_output = os.path.join(
                chipped_label_folder, chip_name
            )

            image_chip = gdal.Translate(
                image_output,
                image,
                srcWin=[x_offset, y_offset, chip_size, chip_size]
            )

            label_chip = gdal.Translate(
                label_output,
                label,
                srcWin=[x_offset, y_offset, chip_size, chip_size]
            )

            if image_chip is None or label_chip is None:
                raise RuntimeError(f"Failed to create chip: {chip_name}")

            image_chip = None
            label_chip = None

    image = None
    label = None

    print(f"Finished: {image_name}")


# Process all image files
image_files = sorted(
    filename for filename in os.listdir(image_folder)
    if filename.lower().endswith((".tif", ".tiff"))
)

if not image_files:
    raise FileNotFoundError("No TIFF images found.")

for filename in image_files:
    image_path = os.path.join(image_folder, filename)
    label_path = os.path.join(label_folder, filename)

    if not os.path.isfile(label_path):
        print(f"Skipping {filename}: label not found.")
        continue

    chip_image_and_label(image_path, label_path, chip_size)

print("\nChipping complete.")
print(f"Images saved to: {chipped_image_folder}")
print(f"Labels saved to: {chipped_label_folder}")
