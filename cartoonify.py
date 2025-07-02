# Import necessary libraries
import cv2
import tkinter as tk
from tkinter import filedialog, messagebox
import numpy as np
import matplotlib.pyplot as plt
import os
import sys

# Function to cartoonify an image
def cartoonify(ImagePath):
    # Read the image
    originalmage = cv2.imread(ImagePath)

    if originalmage is None:
        print("Cannot find any image. Choose an appropriate file.")
        sys.exit()

    # Convert image to RGB (from BGR used in OpenCV)
    originalmage = cv2.cvtColor(originalmage, cv2.COLOR_BGR2RGB)

    # Step 1: Sharpen the image
    kernel = np.array([[-1, -1, -1],
                       [-1, 9, -1],
                       [-1, -1, -1]])
    sharpenedImage = cv2.filter2D(originalmage, -1, kernel)

    # Step 2: Apply aggressive bilateral filter for smoothing
    smoothColorImage = cv2.bilateralFilter(sharpenedImage, d=15, sigmaColor=300, sigmaSpace=300)

    # Step 3: Convert to grayscale
    grayScaleImage = cv2.cvtColor(smoothColorImage, cv2.COLOR_RGB2GRAY)

    # Step 4: Use adaptive thresholding for edge detection
    smoothGrayScale = cv2.GaussianBlur(grayScaleImage, (5, 5), 0)
    getEdge = cv2.adaptiveThreshold(smoothGrayScale, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)

    # Step 5: Apply aggressive median filter to the edge mask to remove black dots
    getEdge = cv2.medianBlur(getEdge, 5)

   # Step 6: Apply additional bilateral filter to the edge mask
    getEdge = cv2.bilateralFilter(getEdge, d=5, sigmaColor=200, sigmaSpace=200)

    # Step 7: Combine edges and smooth color image
    cartoonImage = cv2.bitwise_and(smoothColorImage, smoothColorImage, mask=getEdge)

    # Resize images dynamically while maintaining aspect ratio
    ReSized1 = resize_image(originalmage)
    ReSized2 = resize_image(sharpenedImage)
    ReSized3 = resize_image(getEdge)
    ReSized4 = resize_image(cartoonImage)

    # Display the transition of images
    images = [ReSized1, ReSized2, ReSized3, ReSized4]

    fig, axes = plt.subplots(
        2,
        2,
        figsize=(10, 10),
        subplot_kw={"xticks": [], "yticks": []},
        gridspec_kw=dict(hspace=0.1, wspace=0.1),
    )

    for i, ax in enumerate(axes.flat):
        ax.imshow(images[i], cmap="gray" if i == 2 else None)

    plt.show()

    # Save the final cartoonified image
    save(ReSized4, ImagePath)

# Function to dynamically resize images while maintaining aspect ratio
def resize_image(image, width=960):
    original_height, original_width = image.shape[:2]
    aspect_ratio = width / original_width
    new_height = int(original_height * aspect_ratio)
    return cv2.resize(image, (width, new_height))

# Function to upload an image file using Tkinter's file dialog
def upload():
    root = tk.Tk()
    root.withdraw()  # Hide the main Tkinter window

    ImagePath = filedialog.askopenfilename(title="Select an Image File")

    if ImagePath:
        cartoonify(ImagePath)

# Function to save the cartoonified image
def save(cartoonImage, ImagePath):
    newName = "cartoonified_Image"
    path1 = os.path.dirname(ImagePath)
    extension = os.path.splitext(ImagePath)[1]

    path = os.path.join(path1, newName + extension)

    cv2.imwrite(path, cv2.cvtColor(cartoonImage, cv2.COLOR_RGB2BGR))

    messagebox.showinfo(
        title="Image Saved", message=f"Image saved by name {newName} at {path}"
    )

# Run the upload function to select and process an image
upload()
