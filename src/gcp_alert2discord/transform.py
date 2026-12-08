lazy from .models import discord, gcm_alert

SEVERITY_PLACEHOLDER = 'no severity'


def format_embed(alert: gcm_alert.AlertPayload) -> discord.ExecuteWebhookBody:
    incident = alert['incident']

    if incident.get('state') == 'closed':
        title = 'Incident Closed'
        color = 0x000080
    elif incident.get('renotify', False):
        title = 'Reminder: incident still open'
        color = 0x804000
    else:
        title = 'New Incident Opened'
        color = 0x800000

    embed: discord.Embed = {
        'title': title,
        'color': color,
        'footer': {
            'text': 'GCP alert forwarded by https://github.com/AlsoBearPerson/gcp-alert2discord'
        }
    }
    fields: list[discord.EmbedField] = []

    severity = incident.get('severity', SEVERITY_PLACEHOLDER)
    if severity != SEVERITY_PLACEHOLDER:
        fields.append({
            'name': 'severity',
            'value': severity,
            'inline': True,
        })

    if summary := incident.get('summary'):
        if len(summary) > 2000:
            summary = summary[:2000] + '[...]'
        embed['description'] = summary
    if url := incident.get('url'):
        embed['url'] = url

    if observed_value := incident.get('observed_value'):
        fields.append({
            'name': 'Observed Value',
            'value': observed_value,
        })
    if threshold_value := incident.get('threshold_value'):
        fields.append({
            'name': 'Threshold',
            'value': threshold_value,
        })

    if fields:
        embed['fields'] = fields

    return {
        'embeds': [embed],
        # Suppress any stray user pings
        'allowed_mentions': {'parse': []},
    }
