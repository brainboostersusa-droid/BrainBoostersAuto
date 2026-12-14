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
    # Check if quiz_data.json exists
    if not os.path.exists("quiz_data.json"):
        print("Error: quiz_data.json nahi mili. Pehle generate_data.py chalayein.")
        return

    with open("quiz_data.json", "r", encoding="utf-8") as f:
        questions = json.load(f)

    clips = []
    W, H = 1920, 1080
    
    # Ubuntu server ke liye fonts (Kyunki arial nahi hota wahan)
    try:
        font_title = ImageFont.truetype("DejaVuSans-Bold.ttf", 70)
        font_opt = ImageFont.truetype("DejaVuSans.ttf", 50)
    except:
        font_title = ImageFont.load_default()
        font_opt = ImageFont.load_default()

    print("Video clips banaye ja rahe hain...")

    for i, q in enumerate(questions):
        audio_file = f"voice_{i}.mp3"
        
        # Audio text tayar karein (Sawal + Options + Answer)
        full_text = q["question"] + ". Options are: " + ", ".join(q["options"]) + ". The correct answer is " + q["answer"]
        
        # Awaaz generate karein
        asyncio.run(generate_audio(full_text, audio_file))

        # Image banayein
        img = Image.new("RGB", (W, H), color=(15, 25, 60))
        draw = ImageDraw.Draw(img)
        
        # Question likhein
        draw.text((100, 100), f"Q{i+1}: {q['question']}", font=font_title, fill="white")
        
        # Options ko boxes mein dikhayein
        y = 300
        for opt in q["options"]:
            draw.rounded_rectangle([(100, y), (900, y+100)], radius=20, fill=(40, 80, 150), outline="yellow", width=5)
            draw.text((130, y+20), opt, font=font_opt, fill="white")
            y += 150
            
        img_path = f"temp_q_{i}.png"
        img.save(img_path)
        
        # Audio aur Image ko jodein
        audio_clip = AudioFileClip(audio_file)
        duration = audio_clip.duration + 2 # 2 second ka pause
        clip = ImageClip(img_path).set_duration(duration).set_audio(audio_clip)
        clips.append(clip)

    print("Final video render ho rahi hai... (Isme time lagega)")
    
    # Saare clips ko jodein
    final_video = concatenate_videoclips(clips, method="compose")
    final_video.write_videofile("Viral_Quiz_Video.mp4", fps=24)
    
    print("Mubarak ho! Video ban gayi: Viral_Quiz_Video.mp4")

if __name__ == "__main__":
    create_video()