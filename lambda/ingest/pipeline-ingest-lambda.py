import json
import boto3
import base64
import os
import uuid
from datetime import datetime

s3 = boto3.client('s3')
sfn = boto3.client('stepfunctions')

BUCKET = os.environ['BUCKET_NAME']
STATE_MACHINE_ARN = os.environ['STATE_MACHINE_ARN']

def lambda_handler(event, context):
    try:
        body = json.loads(event.get('body', '{}'))
        file_content = body.get('file_content')
        file_name = body.get('file_name', 'upload.csv')
        user_email = body.get('user_email', '')

        if not file_content:
            return respond(400, {'error': 'Missing file_content'})

        decoded = base64.b64decode(file_content).decode('utf-8')
        lines = decoded.strip().split('\n')
        if len(lines) < 2:
            return respond(400, {'error': 'CSV must have header + at least 1 row'})

        job_id = str(uuid.uuid4())[:8]
        timestamp = datetime.utcnow().strftime('%Y%m%d-%H%M%S')
        s3_key = f'raw/{timestamp}-{job_id}-{file_name}'

        s3.put_object(Bucket=BUCKET, Key=s3_key,
                      Body=decoded.encode('utf-8'), ContentType='text/csv')

        execution = sfn.start_execution(
            stateMachineArn=STATE_MACHINE_ARN,
            name=f'job-{job_id}',
            input=json.dumps({
                'job_id': job_id, 'bucket': BUCKET,
                's3_key': s3_key, 'user_email': user_email,
                'file_name': file_name
            })
        )
        return respond(200, {
            'message': 'Upload successful. Processing started.',
            'job_id': job_id,
            'execution_arn': execution['executionArn']
        })
    except Exception as e:
        print(f'Error: {e}')
        return respond(500, {'error': str(e)})

def respond(status, body):
    return {'statusCode': status,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps(body)}
