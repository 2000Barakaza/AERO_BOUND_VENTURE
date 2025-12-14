from email.message import EmailMessage
import os
from aiosmtplib import SMTP  # Removed extra space; keep if you plan to use it later, else remove
from dotenv import load_dotenv
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType  # Added MessageSchema
from pydantic import EmailStr

load_dotenv()  # Loads .env from current dir; in Docker, ensure .env is available

conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
    MAIL_FROM=os.getenv("MAIL_FROM"),
    MAIL_PORT=int(os.getenv("MAIL_PORT", 587)),  # Default if missing
    MAIL_SERVER=os.getenv("MAIL_SERVER"),
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

async def send_email_async(subject: str, recipients: list[EmailStr], body_text: str):
    html = f"""
    <h2>{subject}</h2>
    <br>
    <p>{body_text}</p>
    <br/>
    <br/>
    <br/>
    <p>Best regards</p>
    <p>Aero Bound Venture Team</p>
    """
    message = MessageSchema(
        subject=subject,
        recipients=recipients,
        body=html,
        subtype=MessageType.html
    )
    fm = FastMail(conf)
    await fm.send_message(message)




    #message = EmailMessage()
    #message["From"] = f"{os.getenv("MAIL_FROM_NAME")}"
    #message["To"] = recipient 
    #message["Subject"] = subject 
    #message.set_constent(body)

    #smtp = SMTP(
    #   hostname =os.getenv("MAIL_HOST"),
    #    port =int(os.getenv("MAIL_PORT")),
    #    start_tls=True,
    #)

    #await smtp.connect()
    #await smtp.starttls()
    #await smtp.login(os.getenv("MAIL_USERNAME"), os.getenv("MAIL_PASSWORD"))
    #await smtp.quit()



