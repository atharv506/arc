import requests
import json
import subprocess
import webbrowser

MODEL = "mistral"

SYSTEM_PROMPT = """
You are ARC.

If the user mentions YouTube, Google, Spotify, etc., use open_website.
Use open_app only for installed desktop apps.

Format:
{
  "action": "action_name",
  "parameters": {}
}

Available actions:
- open_app (app_name)
- open_website (url)
- play_music (query)
- log_task (description)
- status ()
- none (for normal conversation)

If no action is needed:
{
  "action": "none",
  "response": "short reply"
}

No extra text outside JSON.
"""

def build_prompt(user_input):
    return f"""
{SYSTEM_PROMPT}

USER: {user_input}
ARC:
"""
def log_task(description):
    with open("log.txt", "a") as f:
        f.write(description + "\n")

def execute_action(data):
    action = data.get("action")

    if action == "open_app":
        app = data["parameters"].get("app_name").lower()

        if app in ["youtube", "yt"]:
            webbrowser.open("https://youtube.com")
            return "Opening YouTube."

        elif app in ["chrome", "browser"]:
            subprocess.Popen("start chrome", shell=True)
            return "Opening Chrome."

        else:
            try:
                subprocess.Popen(app)
                return f"Opening {app}"
            except:
                return f"Cannot find {app}."

    elif action == "open_website":
        url = data["parameters"].get("url")
        webbrowser.open(url)
        return f"Opening {url}"

    elif action == "play_music":
        query = data["parameters"].get("query")
        webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
        return f"Playing {query}"

    elif action == "log_task":
        desc = data["parameters"].get("description")
        with open("log.txt", "a") as f:
            f.write(desc + "\n")
        return f"Logged: {desc}"

    elif action == "status":
        return "System operational."

    elif action == "none":
        return data.get("response", "")

    else:
        return "Unknown action."

def get_response(user_input):
    prompt = build_prompt(user_input)

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.4,
                "num_predict": 200
            }
        }
    )

    text = response.json()["response"]

    try:
        data = json.loads(text)
        return execute_action(data)
    except:
        return text

def main():
    print("ARC Online.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            break
        if user_input.startswith("/log "):
            task = user_input[5:]
            log_task(task)
            print("ARC: Logged.")
            continue

        reply = get_response(user_input)
        print("ARC:", reply)

if __name__ == "__main__":
    main()