import json
import os
import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["ANALYTICS_TABLE"])

def lambda_handler(event, context):
    for record in event["Records"]:
        body = json.loads(record["body"])

        table.update_item(
            Key={
                "InstanceId": body["detail"]["instance-id"]
            },
            UpdateExpression="""
                SET InstanceState = :state,
                    LastUpdated = :time,
                    Region = :region
            """,
            ExpressionAttributeValues={
                ":state": body["detail"]["state"],
                ":time": body["time"],
                ":region": body["region"]
            }
        )

    return {"statusCode": 200}