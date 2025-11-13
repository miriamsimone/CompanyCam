"""
Create a simple test image that simulates a roof for testing the API.
"""
from PIL import Image, ImageDraw, ImageFont

# Create a 800x600 image with a light blue sky background
img = Image.new('RGB', (800, 600), color=(135, 206, 235))

draw = ImageDraw.Draw(img)

# Draw a simple roof structure (brown/red shingles)
# Draw roof sections to simulate shingles
colors = [(139, 69, 19), (160, 82, 45), (120, 60, 20)]  # Different brown shades

# Top section - simulate some shingles
for i in range(0, 800, 50):
    for j in range(50, 250, 30):
        color = colors[(i + j) % 3]
        draw.rectangle([i, j, i + 48, j + 28], fill=color, outline=(80, 40, 10))

# Middle section - add some damage (lighter patches to simulate missing/damaged shingles)
# Missing shingles area (top right)
draw.rectangle([550, 100, 650, 180], fill=(200, 200, 180), outline=(100, 100, 80))

# Hail damage marks (middle area)
for x in range(250, 400, 30):
    for y in range(120, 200, 35):
        draw.ellipse([x, y, x + 15, y + 15], fill=(100, 50, 20))

# Wind damage (lifted shingles - bottom left)
draw.polygon([(50, 200), (150, 200), (160, 210), (40, 210)], fill=(180, 90, 40))

# Bottom section - more normal shingles
for i in range(0, 800, 50):
    for j in range(300, 550, 30):
        color = colors[(i + j) % 3]
        draw.rectangle([i, j, i + 48, j + 28], fill=color, outline=(80, 40, 10))

# Add some visible plywood in the damaged area
draw.rectangle([560, 110, 640, 170], fill=(222, 184, 135), outline=(160, 120, 80))
# Draw wood grain lines
for y in range(115, 165, 10):
    draw.line([(560, y), (640, y)], fill=(180, 140, 100), width=1)

# Save the image
img.save('test_roof.jpg', 'JPEG')
print("Test image 'test_roof.jpg' created successfully!")
print("Image simulates:")
print("- Normal shingles in various sections")
print("- Missing shingles (top right)")
print("- Hail damage marks (middle)")
print("- Wind damage (bottom left)")
print("- Exposed plywood (damaged area)")
