import json
import os
import boto3
from datetime import datetime

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["AUDIT_TABLE"])

def lambda_handler(event, context):
    for record in event["Records"]:
        body = json.loads(record["body"])

        item = {
            "InstanceId": body["detail"]["instance-id"],
            "Timestamp": body["time"],
            "State": body["detail"]["state"],
            "EventId": body["id"],
            "Region": body["region"],
            "EventSource": body["source"],
            "RecordedAt": datetime.utcnow().isoformat()
        }

        table.put_item(Item=item)

    return {"statusCode": 200}