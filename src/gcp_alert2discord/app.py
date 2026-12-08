"""Webserver wiring for a basic alert-to-discord webhook server.

Users with more nuanced needs may want to use the `transform` package
directly instead.
"""

import base64
import json
import logging
import os

from starlette import applications, requests, responses, routing
import httpx

lazy from .models import gcm_alert
from . import transform


LOG = logging.getLogger(__name__)
WEBHOOK_URL = os.getenv('WEBHOOK_URL', '')


async def healthz(_: requests.Request) -> responses.Response:
    """Basic health responder.

    Usable as a startup and liveness check for container usage.
    """
    return responses.PlainTextResponse('OK')


async def pubsub_wrapped(request: requests.Request) -> responses.Response:
    """Handles pubsub-wrapped alert messages.

    This appear to be what GCP does in the recommended "Direct trigger" setup.
    """
    # cf. https://docs.cloud.google.com/pubsub/docs/push#receive_push
    wrapper = await request.json()
    encoded = wrapper.get('message', {}).get('data', '')
    decoded = base64.b64decode(encoded)
    contents = json.loads(decoded)
    return await handle_alert(contents)


async def raw(request: requests.Request) -> responses.Response:
    """Handles json-encoded alert messages."""
    contents = await request.json()
    return await handle_alert(contents)


async def handle_alert(alert: gcm_alert.AlertPayload) -> responses.Response:
    if not alert:
        return responses.PlainTextResponse("Payload empty or missing", 400)

    # Eventually, we might want to support more nuanced configuration,
    # where the webhook URL used, and maybe formatting tweaks,
    # are altered based on alert projects/labels.
    # For now, we don't bother, it's just a simple firehose funneling the
    # entire notification channel into one discord channel.
    payload = transform.format_embed(alert)
    async with httpx.AsyncClient() as c:
        r = await c.post(WEBHOOK_URL, json=payload)
        if r.is_server_error:
            # If we're having trouble reaching discord, or they're down,
            # let the error fly, and rely on pubsub for retries/backoff.
            # This may result in duplicate messages if our post made it to
            # discord but their response failed to come back,
            # but hopefully that's a fairly unlikely case.
            r.raise_for_status()
        elif r.is_client_error:
            # If discord thinks our request is bad, retries likely won't help,
            # and all we can really do is drop it on the floor and walk away.
            # For now, this includes 429 "too many requests" errors.
            # Eventually this might be improved, but the added state tracking
            # isn't a great fit for our stateless, serverless bridge.
            LOG.error(
                f"Discord said {r.status_code} {r.reason_phrase}",
                extra={'response': await r.aread()})

    return responses.Response()


def app():
    return applications.Starlette(
        routes=[
            routing.Route('/pubsub', pubsub_wrapped, methods=['POST']),
            routing.Route('/raw', raw, methods=['POST']),
            routing.Route('/healthz', healthz),
        ]
    )
