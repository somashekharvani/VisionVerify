import os
import csv
import json
from PIL import Image, ImageDraw, ImageFilter

def generate_test_data():
    # Setup directories
    data_dir = "data"
    images_dir = os.path.join(data_dir, "images")
    os.makedirs(images_dir, exist_ok=True)

    # 1. Generate synthetic_claims.csv
    csv_path = os.path.join(data_dir, "synthetic_claims.csv")
    claims_headers = ["claim_id", "user_id", "user_claim", "images", "user_history", "evidence_req", "expected_status"]
    
    claims_rows = [
        ["C001", "U101", "Rear bumper has a crack from being hit", "rear_bumper_clear.jpg,rear_bumper_closeup.jpg", "No past claims", "Clear images of bumper in good light", "SUPPORTED"],
        ["C002", "U102", "Front windshield cracked", "windshield_intact_1.jpg,windshield_intact_2.jpg", "1 past claim", "Clear view of front windshield", "CONTRADICTED"],
        ["C003", "U103", "Laptop screen cracked", "laptop_blurry.jpg,laptop_partial.jpg", "No past claims", "Clear view of screen", "NOT_ENOUGH_INFORMATION"],
        ["C004", "U104", "Scratch on front passenger door", "passenger_door_scratch.jpg", "No past claims", "Clear image of passenger side door", "SUPPORTED"],
        ["C005", "U105", "Dent on driver side fender", "driver_fender_clean.jpg", "2 past claims", "Clear image of driver fender", "CONTRADICTED"],
        ["C006", "U106", "Water damage to smartphone screen", "phone_back_only.jpg", "No past claims", "Clear image of phone front and back", "NOT_ENOUGH_INFORMATION"],
        ["C007", "U107", "Broken side mirror", "side_mirror_broken.jpg", "No past claims", "Clear image of passenger mirror", "SUPPORTED"],
        ["C008", "U108", "Cracked headlight", "headlight_intact.jpg", "High risk, 3 past claims", "Clear view of front headlights", "CONTRADICTED"],
        ["C009", "U109", "Dent on roof of car", "car_roof_dark.jpg", "No past claims", "Clear view of roof in good lighting", "NOT_ENOUGH_INFORMATION"],
        ["C010", "U110", "Cracked tablet screen", "tablet_front_crack.jpg", "No past claims", "Clear image of tablet screen", "SUPPORTED"]
    ]

    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(claims_headers)
        writer.writerows(claims_rows)
    print(f"Generated {csv_path}")

    # 2. Generate synthetic_vision_cache.json
    cache_path = os.path.join(data_dir, "synthetic_vision_cache.json")
    vision_cache = {
        "rear_bumper_clear.jpg": {
            "image_clarity": "good",
            "visible_parts": ["rear_bumper"],
            "visible_issues": ["crack"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        "rear_bumper_closeup.jpg": {
            "image_clarity": "good",
            "visible_parts": ["rear_bumper"],
            "visible_issues": ["crack"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        "windshield_intact_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["windshield"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True
        },
        "windshield_intact_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["windshield"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True
        },
        "laptop_blurry.jpg": {
            "image_clarity": "poor",
            "visible_parts": ["laptop"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": False
        },
        "laptop_partial.jpg": {
            "image_clarity": "mediocre",
            "visible_parts": ["screen"],
            "visible_issues": ["crack"],
            "damage_extent": "low",
            "coverage_adequate": False
        },
        "passenger_door_scratch.jpg": {
            "image_clarity": "good",
            "visible_parts": ["passenger_door"],
            "visible_issues": ["scratch"],
            "damage_extent": "low",
            "coverage_adequate": True
        },
        "driver_fender_clean.jpg": {
            "image_clarity": "good",
            "visible_parts": ["driver_fender"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True
        },
        "phone_back_only.jpg": {
            "image_clarity": "good",
            "visible_parts": ["phone_back"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": False
        },
        "side_mirror_broken.jpg": {
            "image_clarity": "good",
            "visible_parts": ["side_mirror"],
            "visible_issues": ["broken"],
            "damage_extent": "high",
            "coverage_adequate": True
        },
        "headlight_intact.jpg": {
            "image_clarity": "good",
            "visible_parts": ["headlight"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True
        },
        "car_roof_dark.jpg": {
            "image_clarity": "poor",
            "visible_parts": ["car_roof"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": False
        },
        "tablet_front_crack.jpg": {
            "image_clarity": "good",
            "visible_parts": ["tablet_screen"],
            "visible_issues": ["crack"],
            "damage_extent": "high",
            "coverage_adequate": True
        }
    }

    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(vision_cache, f, indent=4)
    print(f"Generated {cache_path}")

    # 3. Generate Mock Images
    image_specs = {
        "rear_bumper_clear.jpg": {"bg": (80, 80, 85), "shapes": [("rect", (50, 150, 450, 200), (120, 120, 125)), ("line", (100, 175, 400, 175), (200, 50, 50), 3)]},
        "rear_bumper_closeup.jpg": {"bg": (120, 120, 125), "shapes": [("line", (50, 150, 450, 150), (200, 50, 50), 6)]},
        "windshield_intact_1.jpg": {"bg": (200, 220, 240), "shapes": [("rect", (100, 100, 400, 300), (230, 245, 255))]}, # Clean glass area
        "windshield_intact_2.jpg": {"bg": (200, 220, 240), "shapes": [("rect", (50, 50, 450, 350), (230, 245, 255))]}, # Clean glass area
        "laptop_blurry.jpg": {"bg": (50, 50, 50), "blur": True}, # Blurry screen
        "laptop_partial.jpg": {"bg": (50, 50, 50), "crop": True}, # Cropped screen area
        "passenger_door_scratch.jpg": {"bg": (180, 50, 50), "shapes": [("line", (150, 100, 350, 300), (220, 220, 220), 2)]}, # Red door with scratch
        "driver_fender_clean.jpg": {"bg": (50, 120, 180), "shapes": [("rect", (100, 100, 400, 300), (60, 130, 190))]}, # Clean blue panel
        "phone_back_only.jpg": {"bg": (30, 30, 30), "shapes": [("rect", (150, 50, 350, 450), (10, 10, 10)), ("circle", (250, 120), 40, (50, 50, 50))]}, # Camera bump on back
        "side_mirror_broken.jpg": {"bg": (100, 100, 105), "shapes": [("rect", (120, 150, 380, 350), (180, 180, 185)), ("line", (150, 150, 350, 350), (50, 50, 50), 2), ("line", (350, 150, 150, 350), (50, 50, 50), 2)]}, # Cracked mirror surface
        "headlight_intact.jpg": {"bg": (40, 40, 45), "shapes": [("rect", (150, 180, 350, 320), (250, 250, 200))]}, # Glowing clean headlight
        "car_roof_dark.jpg": {"bg": (10, 10, 15), "dark": True}, # Very low light image
        "tablet_front_crack.jpg": {"bg": (20, 20, 20), "shapes": [("rect", (80, 40, 420, 460), (240, 240, 240)), ("line", (100, 80, 400, 420), (50, 50, 50), 4)]}
    }

    for name, spec in image_specs.items():
        img = Image.new("RGB", (500, 500), spec.get("bg", (128, 128, 128)))
        draw = ImageDraw.Draw(img)

        # Draw shapes if any
        for shape in spec.get("shapes", []):
            stype = shape[0]
            if stype == "rect":
                draw.rectangle(shape[1], fill=shape[2], outline=(0, 0, 0))
            elif stype == "line":
                draw.line(shape[1], fill=shape[2], width=shape[3])
            elif stype == "circle":
                center = shape[1]
                radius = shape[2]
                draw.ellipse([center[0]-radius, center[1]-radius, center[0]+radius, center[1]+radius], fill=shape[3])

        # Apply dark/blur/crop special behaviors
        if spec.get("blur", False):
            img = img.filter(ImageFilter.GaussianBlur(15))
        if spec.get("dark", False):
            # Already created with very dark bg, we can also apply darkness
            img = Image.eval(img, lambda x: x * 0.1)
        if spec.get("crop", False):
            # Crop a small corner to simulate partial view
            cropped = Image.new("RGB", (500, 500), (0, 0, 0))
            cropped.paste(img.crop((0, 0, 150, 150)), (0, 0))
            img = cropped

        img.save(os.path.join(images_dir, name))
    print(f"Generated {len(image_specs)} mock images in {images_dir}")

if __name__ == "__main__":
    generate_test_data()
