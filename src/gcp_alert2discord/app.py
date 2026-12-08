import base64
import json
import logging
import os

from starlette import applications, requests, responses, routing
import httpx

from .models import gcm_alert
from . import transform


LOG = logging.getLogger(__name__)
WEBHOOK_URL = os.getenv('WEBHOOK_URL', '')


async def healthz(_: requests.Request) -> responses.Response:
    return responses.PlainTextResponse('OK')


async def pubsub_wrapped(request: requests.Request) -> responses.Response:
    # cf. https://docs.cloud.google.com/pubsub/docs/push#receive_push
    wrapper = await request.json()
    encoded = wrapper.get('message', {}).get('data', '')
    decoded = base64.b64decode(encoded)
    contents = json.loads(decoded)
    return await handle_alert(contents)


async def raw(request: requests.Request) -> responses.Response:
    contents = await request.json()
    return await handle_alert(contents)


async def handle_alert(alert: gcm_alert.AlertPayload) -> responses.Response:
    payload = transform.format_embed(alert)
    async with httpx.AsyncClient() as c:
        r = await c.post(WEBHOOK_URL, json=payload)
        if r.is_server_error:
            r.raise_for_status()
        elif r.is_client_error:
            LOG.error(
                f"Discord said {r.status_code} {r.reason_phrase}",
                extra={'response': await r.aread()})

    return responses.PlainTextResponse('OK')


def app():
    return applications.Starlette(
        routes=[
            routing.Route('/pubsub', pubsub_wrapped, methods=['POST']),
            routing.Route('/raw', raw, methods=['POST']),
            routing.Route('/healthz', healthz),
        ]
    )
