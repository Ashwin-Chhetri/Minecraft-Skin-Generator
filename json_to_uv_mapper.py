import json
from PIL import Image
import sys
import os

# Check for command-line arguments
if len(sys.argv) < 2:
    print("Usage: python json_to_uv_mapper.py <input_file>")
    sys.exit(1)

input_file = sys.argv[1]

# Load the JSON
with open(input_file, "r") as f:
    pixel_data = json.load(f)

# Load the mask layer
mask_layer = Image.open("templates/mask_layer.png")

# Create a blank image to hold only explicitly defined pixels
mapped_image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))

# Map JSON pixel data onto the mapped image
for coord, label in pixel_data.items():
    # Remove parentheses and split into x, y
    x, y = coord.strip("()").split(",")
    x, y = int(x), int(y)

    # Check mask layer
    mask_pixel = mask_layer.getpixel((x, y))
    if mask_pixel == (0, 0, 0, 255):  # Black pixel in mask layer
        if label is None:
            continue  # Skip if label is None

        # Determine color
        hex_color = label.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)

        # Apply color to mapped image
        mapped_image.putpixel((x, y), (r, g, b, 255))

# Save the mapped image directly as the final output
output_file = os.path.join("output", os.path.splitext(os.path.basename(input_file))[0] + ".png")
mapped_image.save(output_file, "PNG")

print(f"Skin saved as {output_file}")