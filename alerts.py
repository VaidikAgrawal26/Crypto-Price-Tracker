import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def send_email_alert(coin_name, price, threshold):
    """
    Sends an email alert when a coin price crosses a threshold.
    """
    sender_email = os.getenv("EMAIL_SENDER")
    sender_password = os.getenv("EMAIL_PASSWORD")
    receiver_email = os.getenv("EMAIL_RECEIVER")

    if not all([sender_email, sender_password, receiver_email]):
        print("Error: Missing email credentials in .env file.")
        return False

    subject = f"🚨 Crypto Alert: {coin_name} is at ${price:,.2f}"
    body = f"""
    Price Alert!
    
    {coin_name} has crossed your threshold of ${threshold:,.2f}.
    Current Price: ${price:,.2f}
    
    Check your dashboard for more details.
    """

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        # Connect to Gmail's SMTP server
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        print(f"Alert email sent for {coin_name}!")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False
