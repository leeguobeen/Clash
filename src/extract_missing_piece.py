from PIL import Image

def crop_images(image_path, offset_x, offset_y, width, height, output_prefix="cropped_image"):
    try:
        img = Image.open(image_path)
    except FileNotFoundError:
        print(f"Error: Image not found at {image_path}")
        return

    # Define the coordinates for the three images (adjust as needed)
    image_coords = [
        (100, 100),  # Assumed coordinates for the first image
        (200, 200),  # Assumed coordinates for the second image
        (300, 300),  # Assumed coordinates for the third image
    ]

    for i, (x, y) in enumerate(image_coords):
        # Calculate the cropping box
        box = (
            x + offset_x,
            y + offset_y,
            x + offset_x + width,
            y + offset_y + height,
        )

        # Crop the image
        cropped_img = img.crop(box)

        # Save the cropped image
        output_path = f"{output_prefix}_{i+1}.png"
        cropped_img.save(output_path)
        print(f"Cropped image {i+1} saved to {output_path}")

if __name__ == "__main__":
    # Example usage:
    image_path = "slide.png"
    offset_x = -58.3333
    offset_y = -204.167
    width = 50
    height = 50
    crop_images(image_path, offset_x, offset_y, width, height)
