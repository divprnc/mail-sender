import os
import json
import base64
from email.mime.text import MIMEText

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from mailformat import MAIL_TEMPLATE


SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def get_gmail_service():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def load_companies(file_path):
    with open(file_path, "r") as f:
        return json.load(f)


def create_message(sender, to_email, subject, body):
    message = MIMEText(body)
    message["to"] = to_email
    message["from"] = sender
    message["subject"] = subject

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {"raw": raw}


def send_email(service, sender, to_email, subject, body):
    message = create_message(sender, to_email, subject, body)
    service.users().messages().send(userId="me", body=message).execute()


def main():
    sender_email = "your_email@gmail.com"

    companies = load_companies("companies.json")
    service = get_gmail_service()

    for cid, details in companies.items():
        name = details["name"]
        email = details["mail"]

        personalized = MAIL_TEMPLATE.format(name=name)

        print(f"Sending to {name} <{email}> ...")
        send_email(
            service,
            sender_email,
            email,
            "Greetings from Python Automation",
            personalized,
        )

    print("All emails sent successfully.")


if __name__ == "__main__":
    main()
