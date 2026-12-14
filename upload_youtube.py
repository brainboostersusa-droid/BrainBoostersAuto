import os
import datetime
import random
import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
CLIENT_SECRETS_FILE = "client_secrets.json"
TOKEN_FILE = "token.json"

def get_authenticated_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    return googleapiclient.discovery.build("youtube", "v3", credentials=creds)

def upload_video():
    youtube = get_authenticated_service()
    
    topics = ["US Presidents", "American History", "US Geography", "General Knowledge", "Famous Landmarks"]
    selected_topic = random.choice(topics)
    current_date = datetime.datetime.now().strftime("%d %b %Y")
    
    title = f"{selected_topic} Quiz! Can You Score 3/3? 🧠 ({current_date}) #shorts"
    description = f"Test your knowledge on {selected_topic}! Let us know your score in the comments below. Don't forget to subscribe to Brain Boosters for daily quizzes! #quiz #trivia #{selected_topic.replace(' ', '')}"
    tags = ["quiz", "trivia", selected_topic.lower(), "brain boosters", "generalknowledge"]

    body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': tags,
            'categoryId': '27'
        },
        'status': {
            'privacyStatus': 'public',
            'selfDeclaredMadeForKids': False
        }
    }

    media = MediaFileUpload("Viral_Quiz_Video.mp4", chunksize=-1, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    print(f"Uploading: {title}")
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Uploaded {int(status.progress() * 100)}%")
            
    print(f"Video successfully upload ho gayi! Video ID: {response['id']}")

if __name__ == "__main__":
    upload_video()