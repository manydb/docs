#!/usr/bin/env python3
"""The table docs_engines_sessions on DynamoDB Local (up makes it, down drops it). The sidebar lists every table of the server."""
import json, sys, urllib.error, urllib.request

TABLE = 'docs_engines_sessions'
ITEMS = [
    {'user': {'S': 'ann@example.com'}, 'started': {'N': '1718000000'}, 'device': {'S': 'phone'}, 'tags': {'SS': ['beta', 'vip']}},
    {'user': {'S': 'ann@example.com'}, 'started': {'N': '1718090000'}, 'device': {'S': 'laptop'}, 'cart': {'L': [{'S': 'P-0001'}, {'S': 'P-0007'}]}},
    {'user': {'S': 'bob@example.com'}, 'started': {'N': '1718100500'}, 'device': {'S': 'tablet'}, 'address': {'M': {'city': {'S': 'London'}, 'zip': {'S': 'N1 9GU'}}}},
    {'user': {'S': 'chen@example.com'}, 'started': {'N': '1718200000'}, 'device': {'S': 'phone'}, 'tags': {'SS': ['newsletter']}},
    {'user': {'S': 'dana@example.com'}, 'started': {'N': '1718300000'}, 'device': {'S': 'laptop'}, 'score': {'N': '42.5'}},
]


def call(op, **body):
    head = {'X-Amz-Target': 'DynamoDB_20120810.' + op, 'Content-Type': 'application/x-amz-json-1.0',  # the local server checks no signature
            'Authorization': 'AWS4-HMAC-SHA256 Credential=local/20240101/us-east-1/dynamodb/aws4_request, SignedHeaders=host, Signature=0'}
    urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8000/', json.dumps(body).encode(), head), timeout=20).read()


if sys.argv[1] in ('up', 'down'):
    try:
        call('DeleteTable', TableName=TABLE)
    except urllib.error.HTTPError:
        pass  # it was not there
if sys.argv[1] == 'up':
    call('CreateTable', TableName=TABLE, BillingMode='PAY_PER_REQUEST', AttributeDefinitions=[{'AttributeName': 'user', 'AttributeType': 'S'}, {'AttributeName': 'started', 'AttributeType': 'N'}],
         KeySchema=[{'AttributeName': 'user', 'KeyType': 'HASH'}, {'AttributeName': 'started', 'KeyType': 'RANGE'}])
    for item in ITEMS:
        call('PutItem', TableName=TABLE, Item=item)
