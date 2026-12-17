# A11yVR add-on for NVDA: speaks the A11yVR Meetup world's audio description while you're in VRChat.
#
# VRChat worlds can't speak or reach a screen reader. The A11yVR world writes what to say into VRChat's log on
# your own computer, and this add-on reads those lines (logreader.py) and passes them to NVDA:
# - "[A11yVR say] ..." is spoken after whatever NVDA is saying, and shown on a braille display.
# - "[A11yVR say!] ..." cuts off what NVDA is saying first (notices such as "Your vote for A counts").
# - Poster, cube, lab, sort game, theatre and tour lines go to braille only: the world already plays them aloud.
#
# Walking: NVDA normally stops speaking at every key press, so walking with W, A, S and D would cut a
# description off. While VRChat is in front, letter keys and Shift don't stop speech. This is done in memory
# only, never in NVDA's settings, and ends when you leave VRChat or turn the add-on off. Arrow keys and Enter
# still stop speech, as everywhere else.
#
# NVDA+Control+Shift+V says whether the add-on has found VRChat's log, and the last line it spoke.
# NVDA+Control+Shift+H opens the history: everything the world said this session, newest first, in a window you
# can read like a web page (posters and the tour too). Escape closes it and goes back to VRChat.

import time
from collections import deque

import api
import braille
import globalPluginHandler
import inputCore
import speech
import ui
import wx
from keyboardHandler import KeyboardInputGesture
from logHandler import log
from scriptHandler import script

from . import logreader

POLL_MS = 250
HISTORY_SIZE = 500
VRCHAT_APP = "vrchat"  # VRChat.exe, as NVDA names apps
SHIFT_KEYS = (0x10, 0xA0, 0xA1)  # VK_SHIFT, VK_LSHIFT, VK_RSHIFT


def _vrchat_in_front():
	try:
		fg = api.getForegroundObject()
		return fg is not None and fg.appModule.appName == VRCHAT_APP
	except Exception:
		return False


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	def __init__(self):
		super().__init__()
		self._follower = logreader.LogFollower(logreader.default_dir())
		self._fresh = logreader.Deduper()
		self._last_said = ""
		self._history = deque(maxlen=HISTORY_SIZE)
		self._failed = False
		self._saved_effect = None
		self._keep_speaking_while_walking()
		self._timer = wx.PyTimer(self._tick)
		self._timer.Start(POLL_MS)

	def terminate(self):
		try:
			self._timer.Stop()
		finally:
			self._restore_key_effect()
			super().terminate()

	# Walking without cutting speech off.

	def _keep_speaking_while_walking(self):
		try:
			self._saved_effect = KeyboardInputGesture.__dict__["speechEffectWhenExecuted"]
			original = KeyboardInputGesture._get_speechEffectWhenExecuted

			def effect(gesture):
				result = original(gesture)
				if (
					result
					and not inputCore.manager.isInputHelpActive
					and (gesture.vkCode in SHIFT_KEYS or not gesture.shouldReportAsCommand)
					and _vrchat_in_front()
				):
					return None
				return result

			KeyboardInputGesture.speechEffectWhenExecuted = property(effect)
		except Exception:
			self._saved_effect = None
			log.exception("A11yVR: could not stop letter keys interrupting speech in VRChat")

	def _restore_key_effect(self):
		if self._saved_effect is not None:
			KeyboardInputGesture.speechEffectWhenExecuted = self._saved_effect
			self._saved_effect = None

	# Reading the log.

	def _tick(self):
		try:
			lines = self._follower.poll()
			self._failed = False
		except Exception:
			if not self._failed:
				log.exception("A11yVR: reading VRChat's log failed")
			self._failed = True
			return
		for line in lines:
			m = logreader.parse_line(line)
			if not m or not m["text"]:
				continue
			how = logreader.route(m)
			if how == "say":
				if not self._fresh.fresh(m["text"]):
					continue
				if m["now"]:
					speech.cancelSpeech()
				self._last_said = m["text"]
				self._remember(m)
				ui.message(m["text"])
			elif how == "braille":
				self._remember(m)
				if braille.handler:
					braille.handler.message(m["text"])

	def _remember(self, m):
		self._history.append((time.strftime("%H:%M"), m["tag"], m["text"]))

	@script(
		description="Says whether the A11yVR add-on has found VRChat's log, and the last line it spoke",
		category="A11yVR",
		gesture="kb:NVDA+control+shift+v",
	)
	def script_status(self, gesture):
		if self._follower.current is None:
			state = "A11yVR is waiting for VRChat to start."
		else:
			state = "A11yVR is following VRChat's log."
		if self._saved_effect is None:
			state += " Letter keys still interrupt speech."
		last = (" Last: " + self._last_said) if self._last_said else " Nothing said yet."
		ui.message(state + last)

	@script(
		description="Opens everything the A11yVR world said this session, newest first, to read through",
		category="A11yVR",
		gesture="kb:NVDA+control+shift+h",
	)
	def script_history(self, gesture):
		if not self._history:
			ui.message("The A11yVR world hasn't said anything yet.")
			return
		page = logreader.history_html(list(self._history))
		try:
			ui.browseableMessage(page, "A11yVR history", True, closeButton=True)
		except TypeError:  # NVDA before 2025 has no close button
			ui.browseableMessage(page, "A11yVR history", True)
