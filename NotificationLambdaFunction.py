import json
import os
import boto3

sns = boto3.client("sns")

TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]

def lambda_handler(event, context):
    for record in event["Records"]:
        body = json.loads(record["body"])

        instance_id = body["detail"]["instance-id"]
        state = body["detail"]["state"]

        message = {
            "InstanceId": instance_id,
            "State": state,
            "Region": body["region"],
            "Timestamp": body["time"]
        }

        sns.publish(
            TopicArn=TOPIC_ARN,
            Subject="EC2 Instance State Changed",
            Message=json.dumps(message, indent=2)
        )

    return {"statusCode": 200}