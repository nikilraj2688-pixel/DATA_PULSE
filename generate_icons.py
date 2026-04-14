import os
from PIL import Image, ImageDraw, ImageFont

def create_icon(size, filename):
    # Create the directory if it doesn't exist
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    # Create a dark image background
    img = Image.new('RGB', (size, size), color='#0a0e17')
    d = ImageDraw.Draw(img)
    
    # Draw a gradient-like circle
    d.ellipse([(size*0.1, size*0.1), (size*0.9, size*0.9)], outline='#00d4ff', width=max(2, size//20))
    d.ellipse([(size*0.2, size*0.2), (size*0.8, size*0.8)], outline='#b05cff', width=max(2, size//30))
    
    # Draw a stylized pulse/lightning inside
    d.line([(size*0.5, size*0.2), (size*0.4, size*0.5), (size*0.6, size*0.5), (size*0.5, size*0.8)], fill='#00fa9a', width=max(3, size//15))
    
    img.save(filename)
    print(f"Created {filename}")

if __name__ == "__main__":
    create_icon(192, "c:/Users/Nikil Raj/DA Mini/static/icons/icon-192.png")
    create_icon(512, "c:/Users/Nikil Raj/DA Mini/static/icons/icon-512.png")
