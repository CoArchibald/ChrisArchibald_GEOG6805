
import os
import numpy as np
from osgeo import gdal

# Set paths
data_folder = "/Users/chrisarchibald/Desktop/GEOG 6805/Lab6/assignment2_arraytrans_Data"

image_files = ["img1.tif", "img2.tif"]
label_files = ["label1.tif", "label2.tif"]

img_data_list = []
label_data_list = []

# Process images
for filename in image_files:
    image_path = os.path.join(data_folder, filename)
    dataset = gdal.Open(image_path)

    if dataset is None:
        raise FileNotFoundError(image_path)

    orig_image_array = dataset.ReadAsArray()

    print(f"\nOriginal image: {filename}")
    print(orig_image_array)
    print("Shape:", orig_image_array.shape)
    print("Dimensions:", orig_image_array.ndim)

    n_bands, n_rows, n_cols = orig_image_array.shape

    # Reshape image
    reshape_image_array = orig_image_array.reshape(n_bands, -1)

    print(f"\nReshaped image: {filename}")
    print(reshape_image_array)
    print("Shape:", reshape_image_array.shape)
    print("Dimensions:", reshape_image_array.ndim)

    # Transpose image
    trans_reshape_image_array = reshape_image_array.T

    print(f"\nTransposed image: {filename}")
    print(trans_reshape_image_array)
    print("Shape:", trans_reshape_image_array.shape)
    print("Dimensions:", trans_reshape_image_array.ndim)

    img_data_list.append(trans_reshape_image_array)
    dataset = None

# Combine images
print("\nImage list:")
print(img_data_list)
print("List length:", len(img_data_list))
print("Array shapes:", [arr.shape for arr in img_data_list])

img_data_list_vstack = np.vstack(img_data_list)

print("\nVertically stacked images:")
print(img_data_list_vstack)
print("Shape:", img_data_list_vstack.shape)
print("Dimensions:", img_data_list_vstack.ndim)

# Process labels
for filename in label_files:
    label_path = os.path.join(data_folder, filename)
    dataset = gdal.Open(label_path)

    if dataset is None:
        raise FileNotFoundError(label_path)

    orig_label_array = dataset.ReadAsArray()

    print(f"\nOriginal label: {filename}")
    print(orig_label_array)
    print("Shape:", orig_label_array.shape)
    print("Dimensions:", orig_label_array.ndim)

    # Flatten label
    flatten_label_array = orig_label_array.flatten()

    print(f"\nFlattened label: {filename}")
    print(flatten_label_array)
    print("Shape:", flatten_label_array.shape)
    print("Dimensions:", flatten_label_array.ndim)

    label_data_list.append(flatten_label_array)
    dataset = None

# Combine labels
print("\nLabel list:")
print(label_data_list)
print("List length:", len(label_data_list))
print("Array shapes:", [arr.shape for arr in label_data_list])

label_data_list_hstack = np.hstack(label_data_list)

print("\nHorizontally stacked labels:")
print(label_data_list_hstack)
print("Shape:", label_data_list_hstack.shape)
print("Dimensions:", label_data_list_hstack.ndim)

# Check matching pixels
print("\nFinal results:")
print("Image shape:", img_data_list_vstack.shape)
print("Label shape:", label_data_list_hstack.shape)

assert (
    img_data_list_vstack.shape[0]
    == label_data_list_hstack.shape[0]
), "Image and label pixel counts do not match."

print("Array transformations completed successfully!")
