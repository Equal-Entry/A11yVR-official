# A11yVR add-on for NVDA: reading the A11yVR world's tagged lines out of VRChat's log.
# No NVDA imports here, so it can be tested on any computer (tools/nvda-addon/test_addon.py).
# The same rules as tools/vrchat-log.js and tools/vrchat-bridge.js in the a11y-worlds repo: change both together.
#
# The world writes lines such as "[A11yVR say] Lobby. People arrive here." into VRChat's log. Only lines with an
# [A11yVR ...] tag are read. The rest of the log holds other players' names; it is skipped and nothing is kept.

import html
import os
import re
import time

_LINE = re.compile(r"\[A11yVR ([a-z]+)(!?)\]\s*(.*)$")
_SELF_TEST = re.compile(r"^(test\b|probe\b)", re.IGNORECASE)
_LOG_NAME = re.compile(r"^output_log_.*\.txt$", re.IGNORECASE)

#: Tags whose words are on a panel and already played as a recording: braille them, never speak them again.
BRAILLE_TAGS = frozenset(("poster", "cube", "lab", "sort", "theatre", "tour"))


def default_dir():
	"""VRChat's log folder on Windows."""
	return os.path.join(os.path.expanduser("~"), "AppData", "LocalLow", "VRChat", "VRChat")


def parse_line(line):
	"""One log line as {"tag", "now", "text"}, or None when it has no A11yVR tag."""
	m = _LINE.search(line)
	if not m:
		return None
	return {"tag": m.group(1), "now": m.group(2) == "!", "text": m.group(3).strip()}


def route(m):
	"""What to do with a parsed line: "say" (speech and braille), "braille" (braille only) or "skip"."""
	if m["tag"] == "say":
		return "say"
	if m["tag"] in BRAILLE_TAGS and not _SELF_TEST.match(m["text"]):
		return "braille"
	return "skip"


#: How each kind of line is labelled in the history. Spoken lines have no label.
_KIND_NAMES = {"poster": "Poster", "cube": "Cube", "lab": "Lab", "sort": "Sort game", "theatre": "Theatre", "tour": "Tour"}


def history_html(entries):
	"""
	The history window's page: entries are (time "HH:MM", tag, text), oldest first; the page lists them newest
	first. Every text is escaped, so a line can't add markup to the page.
	"""
	items = []
	for at, tag, text in reversed(entries):
		label = _KIND_NAMES.get(tag)
		words = (label + ": " + text) if label else text
		items.append("<li>" + html.escape(at) + " " + html.escape(words) + "</li>")
	return (
		"<h1>What the A11yVR world said</h1>"
		"<p>Newest first. Press Escape to close.</p>"
		"<ul>" + "".join(items) + "</ul>"
	)


class Deduper:
	"""Drops a repeat of the same line within `seconds`."""

	def __init__(self, seconds=1.5, clock=time.monotonic):
		self.seconds = seconds
		self.clock = clock
		self.last_text = ""
		self.last_at = None

	def fresh(self, text):
		now = self.clock()
		if text == self.last_text and self.last_at is not None and now - self.last_at < self.seconds:
			return False
		self.last_text = text
		self.last_at = now
		return True


def newest_log(folder):
	"""The newest output_log_*.txt in a folder, or None."""
	try:
		names = os.listdir(folder)
	except OSError:
		return None
	best, best_time = None, -1.0
	for name in names:
		if not _LOG_NAME.match(name):
			continue
		full = os.path.join(folder, name)
		try:
			t = os.path.getmtime(full)
		except OSError:
			continue
		if t > best_time:
			best, best_time = full, t
	return best


def _size(path):
	try:
		return os.path.getsize(path)
	except OSError:
		return 0


class LogFollower:
	"""
	Follows the newest VRChat log in a folder as it grows. poll() returns the whole new lines since the last poll.
	The first log is read from its end (only what happens from now on). When VRChat starts a newer log, that one
	is read from its start. It never moves back to an older-named log: a second VRChat on the same computer keeps
	writing its own older log.
	"""

	def __init__(self, folder, repick_seconds=2.0, clock=time.monotonic):
		self.folder = folder
		self.repick_seconds = repick_seconds
		self.clock = clock
		self.current = None
		self.offset = 0
		self.rest = b""
		self.last_pick = None

	def _pick(self):
		nxt = newest_log(self.folder)
		if nxt and nxt != self.current and (
			self.current is None or os.path.basename(nxt) > os.path.basename(self.current)
		):
			first = self.current is None
			self.current = nxt
			self.rest = b""
			self.offset = _size(nxt) if first else 0
		self.last_pick = self.clock()

	def poll(self):
		if self.current is None or self.clock() - self.last_pick >= self.repick_seconds:
			self._pick()
		if self.current is None:
			return []
		size = _size(self.current)
		if size < self.offset:  # replaced or cut short
			self.offset = 0
		if size == self.offset:
			return []
		with open(self.current, "rb") as f:
			f.seek(self.offset)
			data = f.read(size - self.offset)
		self.offset += len(data)
		parts = (self.rest + data).split(b"\n")
		self.rest = parts.pop()
		return [p.rstrip(b"\r").decode("utf-8", "replace") for p in parts]
