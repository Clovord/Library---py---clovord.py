"""Clovord Python SDK."""

from importlib.metadata import PackageNotFoundError, version

from .bot import Bot
from .commands import CommandTree, Interaction, InteractionFollowup, InteractionResponse
from .errors import (
    Error,
    ExtensionError,
    FieldError,
    HTTPError,
    ValidationError,
)
from .intents import Intents
from .models import (
    Channel,
    DomainlistEntry,
    Guild,
    Member,
    Message,
    PartialMessage,
    Role,
    Typing,
    User,
)
from .prefix_commands import Context, PrefixCommand
from .ui import (
    ActionRow,
    Button,
    ButtonStyle,
    Container,
    MediaGallery,
    MediaGalleryItem,
    Section,
    SelectOption,
    Separator,
    StringSelect,
    TextDisplay,
    Thumbnail,
)
from .rich_presence import RichPresence, RichPresenceError
from .utils.time import format_relative_timestamp, format_timestamp, format_uptime
from .webhook import Webhook

__all__ = [
    "Bot",
    "CommandTree",
    "Context",
    "PrefixCommand",
    "Interaction",
    "InteractionFollowup",
    "InteractionResponse",
    "Error",
    "ExtensionError",
    "FieldError",
    "HTTPError",
    "ValidationError",
    "Intents",
    "Channel",
    "DomainlistEntry",
    "Guild",
    "Member",
    "Message",
    "PartialMessage",
    "Role",
    "Typing",
    "User",
    "ActionRow",
    "Button",
    "ButtonStyle",
    "Container",
    "MediaGallery",
    "MediaGalleryItem",
    "Section",
    "SelectOption",
    "Separator",
    "StringSelect",
    "TextDisplay",
    "Thumbnail",
    "RichPresence",
    "RichPresenceError",
    "format_uptime",
    "format_timestamp",
    "format_relative_timestamp",
    "Webhook",
]

try:
    __version__ = version("clovord.py")
except PackageNotFoundError:
    # Fallback for source-tree usage where distribution metadata is unavailable.
    __version__ = "0.0.0"
