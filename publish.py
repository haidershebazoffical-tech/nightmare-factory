"""Send one finished video to the matching YouTube channel in Buffer."""
import argparse
import base64
import json
import os
import urllib.request
from pathlib import Path

from story_engine import generate_story

ORGANIZATION = "6b3193ceb4c731ab324f5e0a"
CHANNELS = {
    "it": "6b3197f0ff36e1dda204b3b7",  # L'Ora Oscura
    "de": "6b319ab9ff36e1dda2051a85",  # Schattenstunde
    "hi": "6b319823ff36e1dda204b57b",  # Raat Ka Raaz
}
TAGS = {"it": "#shorts #horror #storiehorror", "de": "#shorts #horror #gruselgeschichten",
        "hi": "#shorts #horror #डरावनीकहानी"}

MUTATION = """
mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id } }
    ... on MutationError { message }
  }
}
"""


def send(url, key, data, headers):
    request = urllib.request.Request(url, data=data, method="POST", headers={
        "Authorization": f"Bearer {key}", "User-Agent": "nightmare-factory", **headers})
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.load(response)


def upload(key, video):
    data = video.read_bytes()
    encode = lambda text: base64.b64encode(text.encode()).decode()
    asset = send("https://uploads.buffer.com/uploads", key, data, {
        "Tus-Resumable": "1.0.0",
        "Content-Type": "application/offset+octet-stream",
        "Upload-Length": str(len(data)),
        "Upload-Metadata": f"filename {encode(video.name)},organizationId {encode(ORGANIZATION)}",
    })
    return asset["id"]


def post_input(language, asset_id, draft):
    story = generate_story(language)
    return {
        "channelId": CHANNELS[language],
        "schedulingType": "automatic",
        "mode": "addToQueue",
        "saveToDraft": draft,
        "text": f"{story['title']}\n\n{TAGS[language]}",
        "assets": [{"video": {"id": asset_id}}],
        "metadata": {"youtube": {
            "title": f"{story['title']} #shorts"[:100], "type": "short", "categoryId": "24",
            "privacy": "public", "madeForKids": False, "isAiGenerated": True}},
    }


def publish(language, video, key, draft=True):
    body = {"query": MUTATION,
            "variables": {"input": post_input(language, upload(key, video), draft)}}
    result = send("https://api.buffer.com", key, json.dumps(body).encode(),
                  {"Content-Type": "application/json"})
    created = (result.get("data") or {}).get("createPost") or {}
    if "post" not in created:
        raise RuntimeError(f"Buffer ha rifiutato il post: {result.get('errors') or created}")
    return created["post"]["id"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--language", choices=CHANNELS, required=True)
    args = parser.parse_args()
    key = os.environ.get("BUFFER_API_KEY")
    if not key:
        print("BUFFER_API_KEY non impostata: salto la pubblicazione.")
    else:
        draft = os.environ.get("BUFFER_MODE") != "auto"
        publish(args.language, Path(f"output/videos/nightmare_factory_{args.language}.mp4"), key, draft)
        print("Bozza creata su Buffer." if draft else "Video messo in coda su Buffer.")
