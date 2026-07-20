import requests
import json
import os
from bs4 import BeautifulSoup
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

TWILIO_ACCOUNT = os.getenv("TWILIO_ACCOUNT")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
FROM_WHATSAPP = os.getenv("FROM_WHATSAPP")
TO_WHATSAPP = os.getenv("TO_WHATSAPP")


KEYWORDS = [
    "Salesforce Developer",
    "Salesforce Consultant",
    "Salesforce Architect",
    "Salesforce Technical Lead",
    "Agentforce"
]


def get_jobs():

    url = "https://www.seek.co.nz/salesforce-jobs"

    headers = {
        "User-Agent":
        "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers)

    soup = BeautifulSoup(response.text, "html.parser")

    jobs = []

    for item in soup.find_all("article"):

        title = item.get_text(" ", strip=True)

        if any(keyword.lower() in title.lower()
               for keyword in KEYWORDS):

            jobs.append(title)

    return jobs



def load_seen():

    if os.path.exists("seen_jobs.json"):
        return json.load(open("seen_jobs.json"))

    return []



def save_seen(data):

    json.dump(
        data,
        open("seen_jobs.json","w"),
        indent=2
    )



def send_whatsapp(message):

    url = (
    f"https://api.twilio.com/2010-04-01/"
    f"Accounts/{TWILIO_ACCOUNT}/Messages.json"
    )


    payload = {

        "From": FROM_WHATSAPP,
        "To": TO_WHATSAPP,
        "Body": message
    }


    requests.post(
        url,
        data=payload,
        auth=(
            TWILIO_ACCOUNT,
            TWILIO_TOKEN
        )
    )



jobs = get_jobs()

seen = load_seen()

new_jobs = [
    j for j in jobs
    if j not in seen
]


if new_jobs:

    message = (
        "🚀 Salesforce Jobs NZ\n\n"
        +
        "\n\n".join(
            f"• {job}"
            for job in new_jobs[:10]
        )
    )

    send_whatsapp(message)

    save_seen(
        seen + new_jobs
    )


print(
    f"{datetime.now()} Completed"
)
