# image_operations.py
from PIL import Image

def resize_image(image_path, new_width, new_height):
    image = Image.open(image_path)
    resized_image = Image.resize((new_width, new_height))
    resized_image.save("resized_image.png")

def rotate_image(image_path, angle):
    image = Image.open(image_path)
    rotated_image = Image.rotate(angle)
    rotated_image.save("rotated_image.png")