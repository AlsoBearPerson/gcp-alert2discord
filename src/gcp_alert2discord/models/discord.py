"""TypedDict helpers for discord API objects.

Provided for easier validation and autocomplete during development,
not used at runtime.

Derived from
https://docs.discord.com/developers/resources/message#embed-object
and
https://docs.discord.com/developers/resources/webhook#execute-webhook
as retrieved on 2026-12-07.

Per the backing github repository, the documentation is CC-BY-SA-4.0,
so I suppose that forces this code file derived from it to be, too.

Though beware that the above documentation describes the full embed model,
including any fields seen by a client receiving a message.
Not all of the documented fields are useful or available to writers
submitting a webhook.
As we're only writing, some of that extended functionality is omitted
or stubbed out, here.

Descriptive comments from the documentation were omitted where they
added no further information, i.e. were documenting a field X on type Y
as "X of Y". Unfortunately this was the case for most of them.

See also
https://github.com/Rapptz/discord.py/blob/master/discord/types/embed.py
for a similar effort.
"""

import typing


class ExecuteWebhookBody(typing.TypedDict, total=False):
    # the message contents (up to 2000 characters)
    content: str
    # override the default username of the webhook
    username: str
    # override the default avatar of the webhook
    avatar_url: str
    # true if this is a TTS message
    tts: bool
    # embedded rich content
    embeds: list[Embed]
    # allowed mentions for the message
    allowed_mentions: AllowedMentions
    # the components to include with the message
    # TODO: Typestub noninteractive component types,
    # component V2 likely provides superior formatting options over classic embeds.
    components: list[typing.Never]
    # the contents of the file being sent
    files: list[typing.Never]
    # JSON encoded body of non-file params
    payload_json: typing.Never
    # metadata for the attachments
    attachments: list[typing.Never]
    # message flags combined as a bitfield (only SUPPRESS_EMBEDS, SUPPRESS_NOTIFICATIONS and IS_COMPONENTS_V2 can be set)
    flags: int
    # name of thread to create (requires the webhook channel to be a forum or media channel)
    thread_name: str
    # array of tag ids to apply to the thread (requires the webhook channel to be a forum or media channel)
    applied_tags: list[typing.Never]
    # A poll!
    poll: typing.Never


class AllowedMentions(typing.TypedDict, total=False):
    parse: list[typing.Literal["roles", "users", "everyone"]]
    roles: list[str]
    users: list[str]
    replied_user: bool


class Embed(typing.TypedDict, total=False):
    title: str
    # type of embed (always “rich” for webhook embeds)
    type: typing.Literal["rich"]
    description: str
    url: str
    # timestamp in ISO8601 format
    timestamp: str
    # color code, 24-bit RGB interpreted as an int, red in MSB
    color: int
    footer: EmbedFooter
    image: EmbedMedia
    thumbnail: EmbedMedia
    video: EmbedMedia
    audio: EmbedMedia
    provider: EmbedProvider
    author: EmbedAuthor
    # max 25 fields
    fields: list[EmbedField]
    # components that make up the embed, only present on components type embeds.
    # [ed: So we're not bothering with them here]
    components: list[typing.Never]
    # embed flags combined as a bitfield
    flags: int


class EmbedMedia(typing.TypedDict, total=False):
    """Combined media type stub.

    While the different media types have many more fields,
    most of them are only of interest to readers,
    so we're not bothering with them here.
    """
    # source url
    url: typing.Required[str]
    # alt text
    description: str
    flags: int


class EmbedProvider(typing.TypedDict, total=False):
    name: str
    url: str


class EmbedAuthor(typing.TypedDict, total=False):
    name: typing.Required[str]
    # url of author (only supports http(s))
    url: str
    # url of author icon (only supports http(s) and attachments)
    icon_url: str


class EmbedFooter(typing.TypedDict, total=False):
    # footer text
    text: typing.Required[str]
    # url of footer icon (only supports http(s) and attachments)
    icon_url: str


class EmbedField(typing.TypedDict, total=True):
    name: str
    value: str
    inline: typing.NotRequired[bool]
