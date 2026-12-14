import json
import os
import asyncio
import edge_tts
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageClip, concatenate_videoclips, AudioFileClip

async def generate_audio(text, filename):
    communicate = edge_tts.Communicate(text, "en-US-AriaNeural")
    await communicate.save(filename)

def create_video():
    if not os.path.exists("quiz_data.json"):
        print("Error: quiz_data.json nahi mili.")
        return

    with open("quiz_data.json", "r", encoding="utf-8") as f:
        questions = json.load(f)

    clips = []
    W, H = 1080, 1920 # Vertical Shorts Size
    
    try:
        font_hook = ImageFont.truetype("DejaVuSans-Bold.ttf", 110)
        font_title = ImageFont.truetype("DejaVuSans-Bold.ttf", 70)
        font_opt = ImageFont.truetype("DejaVuSans.ttf", 60)
        font_timer = ImageFont.truetype("DejaVuSans-Bold.ttf", 80)
    except:
        font_hook = font_title = font_opt = font_timer = ImageFont.load_default()

    for i, q in enumerate(questions[:3]): # Sirf 3 sawal Short ke liye
        # 1. HOOK CLIP (Pehle 2 second)
        hook_img = Image.new("RGB", (W, H), color=(255, 0, 0)) # Red background
        hook_draw = ImageDraw.Draw(hook_img)
        hook_text = "Can You Get 3/3?"
        # Center text
        bbox = hook_draw.textbbox((0, 0), hook_text, font=font_hook)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        hook_draw.text(((W-w)/2, (H-h)/2), hook_text, font=font_hook, fill="white")
        
        hook_path = f"hook_{i}.png"
        hook_img.save(hook_path)
        clips.append(ImageClip(hook_path).set_duration(2)) # 2 second ka hook

        # 2. QUESTION & OPTIONS CLIP
        audio_file = f"voice_{i}.mp3"
        full_text = q["question"] + ". Options are: " + ", ".join(q["options"]) + ". The correct answer is " + q["answer"]
        asyncio.run(generate_audio(full_text, audio_file))

        img = Image.new("RGB", (W, H), color=(15, 25, 60))
        draw = ImageDraw.Draw(img)
        
        # Question Title (Text wrap)
        words = q['question'].split()
        lines = []
        current_line = ""
        for word in words:
            if draw.textlength(current_line + " " + word, font=font_title) < W - 100:
                current_line += " " + word if current_line else word
            else:
                lines.append(current_line)
                current_line = word
        lines.append(current_line)

        y_text = 300
        for line in lines:
            draw.text((50, y_text), line, font=font_title, fill="white")
            y_text += 90

        # Options
        y_options = 800
        for opt in q["options"]:
            draw.rounded_rectangle([(50, y_options), (W-50, y_options+150)], radius=30, fill=(40, 80, 150), outline="yellow", width=8)
            draw.text((80, y_options+40), opt, font=font_opt, fill="white")
            y_options += 200

        # Timer (Bottom)
        draw.text((W-200, H-200), "10s", font=font_timer, fill="red")

        img_path = f"temp_q_{i}.png"
        img.save(img_path)
        
        audio_clip = AudioFileClip(audio_file)
        duration = audio_clip.duration + 3 # 3 second sochne ka time
        clip = ImageClip(img_path).set_duration(duration).set_audio(audio_clip)
        clips.append(clip)

    final_video = concatenate_videoclips(clips, method="compose")
    # Yahan file ka naam Viral_Quiz_Video.mp4 rakha hai
    final_video.write_videofile("Viral_Quiz_Video.mp4", fps=30)
    print("Mubarak ho! Short video ban gayi: Viral_Quiz_Video.mp4")

if __name__ == "__main__":
    create_video()