import imaplib
import email
import time
import json
from email.header import decode_header
from email.utils import parsedate_to_datetime
from notifier import send_whatsapp_message
import settings

STATE_FILE = "imap_state.json"

def load_state():
    try:
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"uid_validity": None, "highest_uid": 0}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)

def connect_imap():
    mail = imaplib.IMAP4_SSL(settings.IMAP_SERVER, settings.IMAP_PORT)
    mail.login(settings.EMAIL_USER, settings.EMAIL_PASS)
    # Select with write permissions
    typ, sel_data = mail.select("INBOX", readonly=False)
    if typ != "OK":
        raise Exception("Selecting INBOX failed")
    # The select response has UIDVALIDITY etc
    # e.g. sel_data might contain [b'12345'] etc
    # We can get UIDVALIDITY via mail.response or via IMAP commands if needed
    return mail

def get_uid_validity(mail):
    # Use STATUS to ask the server for UIDVALIDITY
    typ, data = mail.status("INBOX", "(UIDVALIDITY)")
    if typ == "OK":
        # Example response: b'INBOX (UIDVALIDITY 3)'
        response = data[0].decode()
        parts = response.split()
        # parts = ['INBOX', '(UIDVALIDITY', '3)']
        return int(parts[2].strip(')'))
    return None

def parse_email(msg_bytes):
    msg = email.message_from_bytes(msg_bytes)
    subj, enc = decode_header(msg.get("Subject"))[0]
    if isinstance(subj, bytes):
        subj = subj.decode(enc or "utf-8", errors="ignore")
    from_ = msg.get("From")
    date_header = msg.get("Date")
    try:
        dt = parsedate_to_datetime(date_header)
        ts = dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        ts = date_header or "Unknown"
    return subj, from_, ts

def fetch_candidate_uids(mail, last_uid):
    # Search only UIDs > last_uid and UNSEEN
    criteria = f"(UNSEEN UID {last_uid+1}:*)"
    typ, data = mail.uid("SEARCH", None, criteria)
    if typ != "OK":
        return []
    uids = [int(x) for x in data[0].split() if x]
    return uids

def process_new(mail, state):
    last_uid = state.get("highest_uid", 0)
    uids = fetch_candidate_uids(mail, last_uid)
    for uid in uids:
        if uid <= last_uid:
            continue
        typ, fetch_data = mail.uid("FETCH", str(uid), "(BODY.PEEK[])")
        if typ != "OK" or not fetch_data:
            continue
        msg_bytes = None
        for part in fetch_data:
            if isinstance(part, tuple):
                msg_bytes = part[1]
                break
        if not msg_bytes:
            continue
        subj, sender, ts = parse_email(msg_bytes)
        body = f"📧 New Email\nFrom: {sender}\nSubject: {subj}\nTime: {ts}"
        send_whatsapp_message(body)

        # Mark it seen
        st, resp = mail.uid("STORE", str(uid), "+FLAGS", "\\Seen")
        if st == "OK":
            # Only update if STORE succeeded
            state["highest_uid"] = uid
        else:
            print("Failed to mark seen UID:", uid, resp)

def main_loop(poll_interval=30):
    state = load_state()
    while True:
        try:
            mail = connect_imap()
            current_uv = get_uid_validity(mail)
            if current_uv is None:
                print("Warning: could not get UIDVALIDITY")
            else:
                if state.get("uid_validity") != current_uv:
                    # Mailbox reset or changed; reset state
                    print("UIDVALIDITY changed. Resetting highest UID.")
                    state["highest_uid"] = 0
                    state["uid_validity"] = current_uv

            process_new(mail, state)
            save_state(state)
            mail.close()
            mail.logout()
        except Exception as e:
            print("Error:", e)
        time.sleep(poll_interval)

if __name__ == "__main__":
    main_loop()
