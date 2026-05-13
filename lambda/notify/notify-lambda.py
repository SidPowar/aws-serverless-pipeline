import json
import boto3
import os

ses = boto3.client('ses', region_name='us-east-1')
SENDER = os.environ['SENDER_EMAIL']

def lambda_handler(event, context):
    status = event.get('status')
    job_id = event.get('job_id', 'unknown')
    user_email = event.get('user_email', '')
    file_name = event.get('file_name', 'unknown')
    error_msg = event.get('error', '')
    output_key = event.get('output_key', '')

    if not user_email:
        print('No user_email, skipping email')
        return {'notified': False}

    subject, html = build_email(status, job_id, file_name, error_msg, output_key)

    ses.send_email(
        Source=SENDER,
        Destination={'ToAddresses': [user_email]},
        Message={'Subject': {'Data': subject},
                 'Body': {'Html': {'Data': html}}}
    )
    print(f'Email sent to {user_email}')
    return {'notified': True}

def build_email(status, job_id, file_name, error_msg, output_key):
    if status == 'SUCCESS':
        subject = f'[Pipeline] Job {job_id} — Succeeded'
        color, icon, detail = '#1E8449', 'SUCCESS', f'Output: {output_key}'
    else:
        subject = f'[Pipeline] Job {job_id} — Failed'
        color, icon, detail = '#C0392B', 'FAILED', f'Error: {error_msg}'

    html = f'''<html><body style="font-family:Arial;max-width:600px;margin:auto">
      <div style="background:{color};color:white;padding:20px;border-radius:8px 8px 0 0">
        <h2 style="margin:0">{icon}</h2>
      </div>
      <div style="padding:20px;border:1px solid #ddd;border-radius:0 0 8px 8px">
        <p><b>Job ID:</b> {job_id}</p>
        <p><b>File:</b> {file_name}</p>
        <p>{detail}</p>
      </div></body></html>'''
    return subject, html
