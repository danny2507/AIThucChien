import base64
import json
import requests

# === CONFIG ===
API_KEY = "sk-ynL7aCZIHkeoII1uLCzecA"  # 🔒 Replace with your real API key
API_URL = "https://api.thucchien.ai/gemini/v1beta/models/gemini-2.5-flash-image-preview:generateContent"
IMAGE_PATH = "anh3boglicht.png"  # 🖼️ Optional input image

# === READ IMAGE AS BASE64 (optional input) ===
with open(IMAGE_PATH, "rb") as f:
    image_base64 = base64.b64encode(f.read()).decode("utf-8")


prompt_text="""Remove the glitch effect from the image"""
payload = {
    "contents": [
        {
            "parts": [
                {"text": prompt_text},
                 {
                    "inline_data": {
                        "mime_type": "image/png",
                        "data": image_base64
                    }
                }

            ]
        }
    ],
    "generationConfig": {
        "imageConfig": {
            "aspectRatio": "9:16"
        }
    }
}

# === SET HEADERS ===
headers = {
    "Content-Type": "application/json",
    "x-goog-api-key": API_KEY
}

# === SEND REQUEST ===
response = requests.post(API_URL, headers=headers, json=payload)
print("Status code:", response.status_code)

# === HANDLE RESPONSE ===
if response.status_code != 200:
    print("Request failed:")
    print(response.text)
    exit()

data = response.json()
print("Response received successfully!")

# === EXTRACT GENERATED IMAGE ===
try:
    # Extract image data - check all parts to find the one with inlineData
    candidate = data["candidates"][0]
    image_part = None
    
    for i, part in enumerate(candidate["content"]["parts"]):
        if "inlineData" in part:
            image_part = part
            break
    
    if image_part is None:
        print("No inlineData found in any part")
        print("Available parts:", [list(part.keys()) for part in candidate["content"]["parts"]])
        exit()
    
    image_data = image_part["inlineData"]["data"]
    mime_type = image_part["inlineData"]["mimeType"]

    print(f"\nImage data length: {len(image_data)} characters")
    print(f"MIME type: {mime_type}")

    # Decode base64 and save file
    image_bytes = base64.b64decode(image_data)
    output_path = "output.png"
    with open(output_path, "wb") as f:
        f.write(image_bytes)

    print(f"\nImage saved successfully to: {output_path}")
    print(f"Image size: {len(image_bytes)} bytes")

    # Print safety ratings if any
    if "safetyRatings" in candidate:
        print("\nSafety ratings:")
        for r in candidate["safetyRatings"]:
            print(f" - {r['category']}: {r['probability']}")

except KeyError as e:
    print(f"Missing key in response: {e}")
    print("Full response structure:")
    print(json.dumps(data, indent=2))
except Exception as e:
    print("Could not extract image:", e)
    import traceback
    traceback.print_exc()
