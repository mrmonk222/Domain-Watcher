#!/usr/bin/env python3
import whois
import smtplib
import argparse
from email.mime.text import MIMEText
from datetime import datetime, timedelta

def read_domains(file_path):
    with open(file_path, "r") as f:
        domains = [d.strip().replace("http://", "").replace("https://", "").replace("www.", "") for d in f.readlines() if d.strip()]
    return domains

def get_expiry(domain):
    try:
        w = whois.whois(domain)
        exp = w.expiration_date
        if isinstance(exp, list):
            exp = exp[0]
        return exp
    except Exception as e:
        return None

def send_email(smtp_server, smtp_port, smtp_user, smtp_pass, notify_from, notify_to, subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = notify_from
    msg["To"] = notify_to
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.sendmail(notify_from, [notify_to], msg.as_string())

def main():
    parser = argparse.ArgumentParser(description="Domain expiration watcher & reminder")
    parser.add_argument("--domains", required=True, help="Path to domain list file (one per line)")
    parser.add_argument("--alert-days", type=int, required=True, help="Alert before domain expiry (in days)")
    parser.add_argument("--notify-from", required=True, help="Sender email address")
    parser.add_argument("--notify-to", required=True, help="Recipient email address")
    parser.add_argument("--smtp-server", required=True, help="SMTP server host")
    parser.add_argument("--smtp-port", type=int, required=True, help="SMTP server port")
    parser.add_argument("--smtp-user", required=True, help="SMTP username")
    parser.add_argument("--smtp-pass", required=True, help="SMTP password")
    args = parser.parse_args()

    domains = read_domains(args.domains)
    expiring = []

    for d in domains:
        expiry = get_expiry(d)
        if expiry:
            days_left = (expiry - datetime.now()).days
            if days_left <= args.alert_days:
                expiring.append((d, expiry.strftime("%Y-%m-%d"), days_left))

    if expiring:
        body = "Domains expiring soon:\n\n"
        for d, exp, left in expiring:
            body += f"- {d} | Exp: {exp} | Days left: {left}\n"

        send_email(
            args.smtp_server,
            args.smtp_port,
            args.smtp_user,
            args.smtp_pass,
            args.notify_from,
            args.notify_to,
            "⚠ Domain Expiry Reminder",
            body
        )
        print("[+] Notification sent.")
    else:
        print("[+] No domains expiring within alert period.")

if __name__ == "__main__":
    main()
