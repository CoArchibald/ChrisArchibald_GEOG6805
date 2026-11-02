
import os
import numpy as np
import joblib
from osgeo import gdal
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier

gdal.UseExceptions()

# Set paths
lab_folder = "/Users/chrisarchibald/Desktop/GEOG 6805/Lab6"

image_folder = os.path.join(lab_folder, "chipped_image_folder")
label_folder = os.path.join(lab_folder, "chipped_label_folder")
model_folder = os.path.join(lab_folder, "trained_models")

os.makedirs(model_folder, exist_ok=True)

# Find image chips
image_files = sorted(
    filename for filename in os.listdir(image_folder)
    if filename.lower().endswith((".tif", ".tiff"))
)

if not image_files:
    raise FileNotFoundError("No image chips found.")

image_data = []
label_data = []
expected_bands = None

# Read matching chips
for filename in image_files:
    image_path = os.path.join(image_folder, filename)
    label_path = os.path.join(label_folder, filename)

    if not os.path.isfile(label_path):
        raise FileNotFoundError(f"Missing label: {filename}")

    image_dataset = gdal.Open(image_path)
    label_dataset = gdal.Open(label_path)

    if image_dataset is None or label_dataset is None:
        raise RuntimeError(f"Cannot open: {filename}")

    n_bands = image_dataset.RasterCount

    if expected_bands is None:
        expected_bands = n_bands
        print("Image bands:", expected_bands)

    if n_bands != expected_bands:
        raise ValueError(f"Band count differs: {filename}")

    if label_dataset.RasterCount != 1:
        raise ValueError(f"Expected 1 label band: {filename}")

    image = image_dataset.ReadAsArray()
    label = label_dataset.ReadAsArray()

    if image.shape[1:] != label.shape:
        raise ValueError(f"Image and label sizes differ: {filename}")

    # Convert pixels into rows
    pixels = image.reshape(n_bands, -1).T
    classes = label.flatten()

    # Remove invalid pixels
    valid = np.all(np.isfinite(pixels), axis=1)
    valid &= np.isfinite(classes)

    for band_index in range(n_bands):
        nodata = image_dataset.GetRasterBand(
            band_index + 1
        ).GetNoDataValue()

        if nodata is not None:
            if np.isnan(nodata):
                valid &= ~np.isnan(pixels[:, band_index])
            else:
                valid &= pixels[:, band_index] != nodata

    label_nodata = label_dataset.GetRasterBand(
        1
    ).GetNoDataValue()

    if label_nodata is not None:
        if np.isnan(label_nodata):
            valid &= ~np.isnan(classes)
        else:
            valid &= classes != label_nodata

    if np.any(valid):
        image_data.append(pixels[valid])
        label_data.append(classes[valid])

    image_dataset = None
    label_dataset = None

print(f"Processed {len(image_files)} image chips.")

if not image_data:
    raise ValueError("No valid training pixels found.")

# Combine training data
X = np.vstack(image_data)
y = np.hstack(label_data)

print("Training image shape:", X.shape)
print("Training label shape:", y.shape)
print("Number of classes:", len(np.unique(y)))

# Train Random Forest
print("\nTraining Random Forest...")

rf_model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X, y)

rf_path = os.path.join(
    model_folder, "random_forest_model.joblib"
)

joblib.dump(rf_model, rf_path)

print("Random Forest saved:", rf_path)

# Train Decision Tree
print("\nTraining Decision Tree...")

dt_model = DecisionTreeClassifier(
    random_state=42
)

dt_model.fit(X, y)

dt_path = os.path.join(
    model_folder, "decision_tree_model.joblib"
)

joblib.dump(dt_model, dt_path)

print("Decision Tree saved:", dt_path)

print("\nBoth models trained successfully!")
