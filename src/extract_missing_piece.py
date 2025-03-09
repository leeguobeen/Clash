from PIL import Image, ImageChops, ImageDraw

def extract_missing_piece(slide_path, output_path="missing_piece.png"):
    try:
        slide = Image.open(slide_path).convert("RGB")
    except FileNotFoundError:
        print(f"Error: Slide image not found at {slide_path}")
        return

    width, height = slide.size

    # Find the bounding box of the missing piece
    bbox = None
    for x in range(width):
        for y in range(height):
            pixel = slide.getpixel((x, y))
            # Check if the pixel is "transparent" or has a specific color indicating the missing piece
            # This is a placeholder, you'll need to adjust the color condition based on your image
            if pixel[0] > 200 and pixel[1] > 200 and pixel[2] > 200:  # Example: Check for near-white pixels
                bbox = (x, y, width, height)
                break
        if bbox:
            break

    if not bbox:
        print("Error: Could not find the missing piece in the slide image.")
        return

    # Extract the missing piece
    missing_piece = slide.crop(bbox)

    # Save the missing piece
    missing_piece.save(output_path)
    print(f"Missing piece extracted and saved to {output_path}")

if __name__ == "__main__":
    extract_missing_piece("slide.png")
