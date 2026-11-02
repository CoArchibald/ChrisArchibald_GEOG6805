
import os
import numpy as np
import joblib
from osgeo import gdal

gdal.UseExceptions()

# Set paths
lab_folder = "/Users/chrisarchibald/Desktop/GEOG 6805/Lab6"

image_folder = os.path.join(
    lab_folder, "assignment3_Infer_Data", "image"
)

model_folder = os.path.join(lab_folder, "trained_models")
output_folder = os.path.join(lab_folder, "inference_results")

os.makedirs(output_folder, exist_ok=True)

# Read GeoTIFF
def read_geotiff(tiff_file_path):
    dataset = gdal.Open(tiff_file_path)

    if dataset is None:
        raise FileNotFoundError(tiff_file_path)

    image = dataset.ReadAsArray()
    transform = dataset.GetGeoTransform()
    crs = dataset.GetProjection()

    dataset = None

    return image, transform, crs

# Prepare image pixels
def preprocess_data(image):
    bands, height, width = image.shape
    reshaped_image = image.reshape(bands, -1).T

    return reshaped_image

# Save prediction GeoTIFF
def save_geotiff(output_file_path, predictions, transform, crs, width, height):
    predictions = predictions.reshape(height, width)

    driver = gdal.GetDriverByName("GTiff")

    dataset = driver.Create(
        output_file_path,
        width,
        height,
        1,
        gdal.GDT_Float32
    )

    if dataset is None:
        raise RuntimeError(f"Cannot create: {output_file_path}")

    dataset.SetGeoTransform(transform)
    dataset.SetProjection(crs)

    dataset.GetRasterBand(1).WriteArray(
        predictions.astype(np.float32)
    )

    dataset.FlushCache()
    dataset = None

# Set models
models = {
    "Random_Forest": "random_forest_model.joblib",
    "Decision_Tree": "decision_tree_model.joblib"
}

# Set inference images
image_files = [
    "USA_741073.tif",
    "USA_741178.tif"
]

# Run predictions
for model_name, model_filename in models.items():
    model_path = os.path.join(model_folder, model_filename)

    print(f"\nLoading {model_name} model...")
    model = joblib.load(model_path)

    for filename in image_files:
        input_tiff = os.path.join(image_folder, filename)

        print(f"Processing {filename}...")

        # Read image
        image, transform, crs = read_geotiff(input_tiff)

        # Prepare image
        data = preprocess_data(image)

        if data.shape[1] != model.n_features_in_:
            raise ValueError(
                f"{filename} has {data.shape[1]} bands, "
                f"but model expects {model.n_features_in_}."
            )

        # Predict classes
        predictions = model.predict(data)

        # Save result
        image_name = os.path.splitext(filename)[0]

        output_tiff = os.path.join(
            output_folder,
            f"{image_name}_{model_name}.tif"
        )

        height, width = image.shape[1], image.shape[2]

        save_geotiff(
            output_tiff,
            predictions,
            transform,
            crs,
            width,
            height
        )

        print(f"Saved: {output_tiff}")

print("\nAll inference results saved successfully!")
