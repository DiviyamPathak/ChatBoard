import json
import time
import uuid
import boto3
from boto3.dynamodb.conditions import Key
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
TABLE_NAME = 'comments_board'
table = dynamodb.Table(TABLE_NAME)

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

def lambda_handler(event, context):
    method = event.get("httpMethod") or event.get("requestContext", {}).get("http", {}).get("method")
    
    headers = {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
    }

    if method == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": headers,
            "body": json.dumps({"message": "CORS preflight success"})
        }

    if method == "GET":
        try:
            response = table.scan()
            items = response.get('Items', [])
            items.sort(key=lambda x: x.get('createdAt', 0), reverse=True)
            return {
                "statusCode": 200,
                "headers": headers,
                "body": json.dumps(items, cls=DecimalEncoder)
            }
        except Exception as e:
            return {
                "statusCode": 500,
                "headers": headers,
                "body": json.dumps({"error": str(e)})
            }

    if method == "POST":
        try:
            body = json.loads(event.get("body") or "{}")
            name = body.get("name", "").strip()
            message = body.get("message", "").strip()

            if not name:
                return {
                    "statusCode": 400,
                    "headers": headers,
                    "body": json.dumps({"error": "Name is required"})
                }

            if not message:
                return {
                    "statusCode": 400,
                    "headers": headers,
                    "body": json.dumps({"error": "Message is required"})
                }

            comment = {
                "id": str(uuid.uuid4()),
                "name": name,
                "message": message,
                "createdAt": int(time.time() * 1000)
            }

            table.put_item(Item=comment)

            return {
                "statusCode": 201,
                "headers": headers,
                "body": json.dumps(comment)
            }

        except Exception as e:
            return {
                "statusCode": 500,
                "headers": headers,
                "body": json.dumps({"error": str(e)})
            }

\    return {
        "statusCode": 405,
        "headers": headers,
        "body": json.dumps({"error": f"Method {method} Not Allowed"})
    }
