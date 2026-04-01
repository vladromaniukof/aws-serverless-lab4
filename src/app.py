import json
import boto3
import os

TABLE_NAME = os.environ.get("TABLE_NAME")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN")

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")
table = dynamodb.Table(TABLE_NAME)

def handler(event, context):
    try:
        # Отримуємо значення метрики з POST-запиту
        body = json.loads(event.get("body", "{}"))
        metric_value = body.get("value")

        if metric_value is None:
            return {"statusCode": 400, "body": json.dumps({"message": "Missing 'value' in request"})}

        # Отримуємо порогове значення з DynamoDB
        # (Якщо бази ще немає або вона порожня, за замовчуванням беремо поріг 100)
        response = table.get_item(Key={"id": "threshold_1"})
        threshold = int(response.get("Item", {}).get("limit", 100))

        alert_sent = False

        # Порівнюємо значення з порогом. Якщо більше - відправляємо email через SNS
        if int(metric_value) > threshold:
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject="Serverless Alert: Threshold Exceeded!",
                Message=f"Увага! Отримано метрику {metric_value}, що перевищує встановлений поріг {threshold}."
            )
            alert_sent = True

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"alert_sent": alert_sent, "metric": metric_value, "threshold": threshold})
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {"statusCode": 500, "body": json.dumps({"message": "Internal Server Error"})}
