import os
import json
import base64
import mimetypes

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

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


def create_message_with_attachment(sender, to_email, subject, body, attachment_path=None):
    message = MIMEMultipart()
    message["to"] = to_email
    message["from"] = sender
    message["subject"] = subject

    # email text body
    message.attach(MIMEText(body, "plain"))

    if attachment_path and os.path.exists(attachment_path):
        content_type, encoding = mimetypes.guess_type(attachment_path)
        if content_type is None or encoding is not None:
            content_type = "application/octet-stream"

        main_type, sub_type = content_type.split("/", 1)

        with open(attachment_path, "rb") as f:
            attachment = MIMEBase(main_type, sub_type)
            attachment.set_payload(f.read())
            encoders.encode_base64(attachment)

        filename = os.path.basename(attachment_path)
        attachment.add_header("Content-Disposition", "attachment", filename=filename)
        message.attach(attachment)
    else:
        if attachment_path:
            print(f"⚠️ Attachment not found: {attachment_path} (skipping)")

    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {"raw": raw_message}


def send_email(service, sender, to_email, subject, body, attachment_path=None):
    message = create_message_with_attachment(
        sender, to_email, subject, body, attachment_path
    )
    service.users().messages().send(userId="me", body=message).execute()


def main():
    sender_email = "your_email@gmail.com"

    companies = load_companies("companies.json")
    service = get_gmail_service()

    attachment_path = "/Users/divyanshubhaskar/Desktop/mail-sender/companies.json"   # <-- put your resume file name here

    for cid, details in companies.items():
        name = details["name"]
        email = details["mail"]

        personalized = MAIL_TEMPLATE.format(name=name)

        print(f"Sending to {name} <{email}> with attachment ...")
        send_email(
            service,
            sender_email,
            email,
            "Greetings from Python Automation",
            personalized,
            attachment_path=attachment_path,
        )

    print("All emails sent successfully.")


if __name__ == "__main__":
    main()
