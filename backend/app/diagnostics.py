"""Only these fixed diagnostic messages may leave the media worker."""
import re

from .transport import NetworkPolicyError

DENIED = 'Source denied access (HTTP 403 / login required). Try uploading fresh cookies.txt or updating yt-dlp.'
RATE = 'Rate limited by source (HTTP 429). Try again later or use an allowed proxy.'
SIZE = 'Media exceeds server size limit (MAX_OUTPUT_MIB). Select a lower resolution or audio-only.'
TIMEOUT = 'Download timed out or connection was reset by the media CDN.'
POLICY = 'Blocked by outbound network policy (unsupported port, protocol, or private IP).'
CALLS = 'Media request budget exhausted. Try a shorter video or a smaller playlist.'
UNKNOWN = 'The media could not be processed. Check source, format, and server limits.'
MESSAGES = frozenset((DENIED, RATE, SIZE, TIMEOUT, POLICY, CALLS, UNKNOWN))


def classify(exc):
    """Match wrapped yt-dlp errors, never interpolate the error itself."""
    for _ in range(8):
        if exc is None:
            break
        if isinstance(exc, NetworkPolicyError):
            return POLICY
        if isinstance(exc, (TimeoutError, ConnectionResetError, ConnectionAbortedError)):
            return TIMEOUT
        text = str(exc).casefold()
        if re.search(r'http(?: error)?[: ]+429\b|too many requests', text):
            return RATE
        if re.search(r'http(?: error)?[: ]+403\b|sign in to confirm|login required|log in to|sign in to', text):
            return DENIED
        if re.search(r'file too large|max_filesize|max_output_mib|larger than max|exceeded size limit', text):
            return SIZE
        if re.search(r'timed out|timeout|connection (?:was )?(?:reset|aborted)|incomplete upstream response|truncated upstream response|incompleteread|remote end closed', text):
            return TIMEOUT
        if re.search(r'cross-origin post redirect blocked|media redirect limit exceeded|destination denied', text):
            return POLICY
        exc = getattr(exc, 'cause', None) or exc.__cause__ or exc.__context__
    return UNKNOWN
