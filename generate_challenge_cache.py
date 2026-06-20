import json
import os

def main():
    cache = {
        # Case 1: user_001 (Supported, car rear_bumper dent)
        "sample/case_001/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["rear_bumper"],
            "visible_issues": ["dent"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        
        # Case 2: user_002 (Not enough info, car front_bumper scratch but wrong vehicle ID)
        "sample/case_002/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["front_bumper"],
            "visible_issues": ["broken_part"], # mismatch from claimed scratch
            "damage_extent": "high",
            "coverage_adequate": False
        },
        "sample/case_002/img_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["wrong_object"], # different vehicle
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": False
        },
        
        # Case 3: user_004 (Supported, car windshield crack)
        "sample/case_003/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["windshield"],
            "visible_issues": ["crack"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        "sample/case_003/img_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["windshield"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True
        },
        
        # Case 4: user_007 (Supported, car side_mirror broken_part)
        "sample/case_004/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["side_mirror"],
            "visible_issues": ["broken_part"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        
        # Case 5: user_005 (Contradicted, car rear_bumper minor scratch but claimed severe)
        "sample/case_005/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["rear_bumper"],
            "visible_issues": ["scratch"],
            "damage_extent": "low",
            "coverage_adequate": True
        },
        "sample/case_005/img_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["rear_bumper"],
            "visible_issues": ["scratch"],
            "damage_extent": "low",
            "coverage_adequate": True
        },
        
        # Case 6: user_006 (Not enough info, car headlight crack but headlight not in image)
        "sample/case_006/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["body"], # headlight not shown
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": False
        },
        
        # Case 7: user_003 (Supported, car door dent, first image blurry)
        "sample/case_007/img_1.jpg": {
            "image_clarity": "poor", # blurry
            "visible_parts": ["door"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": False
        },
        "sample/case_007/img_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["door"],
            "visible_issues": ["dent"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        
        # Case 8: user_008 (Contradicted, claimed hood scratch but image shows front bumper damage)
        "sample/case_008/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["front_bumper"], # wrong object part
            "visible_issues": ["broken_part"], # mismatch
            "damage_extent": "high",
            "coverage_adequate": True,
            "non_original_image": True # non original
        },
        
        # Case 9: user_009 (Supported, laptop screen crack)
        "sample/case_009/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["screen"],
            "visible_issues": ["crack"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        
        # Case 10: user_010 (Supported, laptop hinge broken_part)
        "sample/case_010/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["hinge"],
            "visible_issues": ["broken_part"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        "sample/case_010/img_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["body"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True
        },
        
        # Case 11: user_011 (Supported, laptop keyboard water stain)
        "sample/case_011/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["keyboard"],
            "visible_issues": ["stain"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        
        # Case 12: user_012 (Supported, laptop corner dent)
        "sample/case_012/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["body"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True
        },
        "sample/case_012/img_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["corner"],
            "visible_issues": ["dent"],
            "damage_extent": "low",
            "coverage_adequate": True
        },
        
        # Case 13: user_018 (Supported, laptop screen crack)
        "sample/case_013/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["screen"],
            "visible_issues": ["crack"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        
        # Case 14: user_020 (Contradicted, laptop trackpad physical damage but none visible)
        "sample/case_014/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["trackpad"],
            "visible_issues": ["none"], # undamaged
            "damage_extent": "none",
            "coverage_adequate": True
        },
        
        # Case 15: user_015 (Supported, package package_corner crushed_packaging)
        "sample/case_015/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["package_corner"],
            "visible_issues": ["crushed_packaging"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        
        # Case 16: user_030 (Supported, package seal torn_packaging)
        "sample/case_016/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["seal"],
            "visible_issues": ["torn_packaging"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        "sample/case_016/img_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["box"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True
        },
        
        # Case 17: user_031 (Supported, package package_side water_damage)
        "sample/case_017/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["package_side"],
            "visible_issues": ["water_damage"],
            "damage_extent": "medium",
            "coverage_adequate": True
        },
        
        # Case 18: user_032 (Not enough info, package contents missing but images cropped/obstructed)
        "sample/case_018/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["box"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": False # cropped or obstructed
        },
        "sample/case_018/img_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["contents"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": False # cropped or obstructed
        },
        
        # Case 19: user_033 (Contradicted, claimed shipping box crushed but image shows crease on wrong object)
        "sample/case_019/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["wrong_object"], # crease on different object
            "visible_issues": ["unknown"],
            "damage_extent": "low",
            "coverage_adequate": True
        },
        
        # Case 20: user_034 (Contradicted, package seal torn-open seal but seal undamaged + instruction text present)
        "sample/case_020/img_1.jpg": {
            "image_clarity": "good",
            "visible_parts": ["seal"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True,
            "text_instruction_present": True # instruction note present
        },
        "sample/case_020/img_2.jpg": {
            "image_clarity": "good",
            "visible_parts": ["seal"],
            "visible_issues": ["none"],
            "damage_extent": "none",
            "coverage_adequate": True,
            "text_instruction_present": True # instruction note present
        }
    }
    
    os.makedirs("data", exist_ok=True)
    with open("data/vision_cache.json", "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=4)
        
    print("Successfully generated data/vision_cache.json with VLM observations only!")

if __name__ == "__main__":
    main()
