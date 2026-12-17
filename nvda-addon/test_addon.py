# Tests for the A11yVR NVDA add-on, run without NVDA: python3 nvda-addon/test_addon.py
# logreader.py is tested directly. The add-on itself (__init__.py) is tested against small stand-ins for the
# NVDA modules it uses, so this checks its logic, not NVDA. Try it in NVDA on Windows before handing it out.
import importlib
import os
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGINS = os.path.join(HERE, "addon", "globalPlugins")
sys.path.insert(0, PLUGINS)
# logreader on its own: importing the a11yvr package would import NVDA's modules.
sys.path.insert(0, os.path.join(PLUGINS, "a11yvr"))
import logreader  # noqa: E402


class Clock:
	def __init__(self):
		self.t = 0.0

	def __call__(self):
		return self.t


class ParseAndRoute(unittest.TestCase):
	def test_parse_finds_the_tag_after_vrchats_date_and_level(self):
		self.assertEqual(
			logreader.parse_line("2026.11.26 01:02:03 Log        -  [A11yVR say] Lobby. People arrive here."),
			{"tag": "say", "now": False, "text": "Lobby. People arrive here."},
		)
		self.assertEqual(logreader.parse_line("x [A11yVR say!] Your vote for A counts.")["now"], True)
		self.assertIsNone(logreader.parse_line("2026.11.26 01:02:03 Log - [Behaviour] OnPlayerJoined SomeoneElse"))
		self.assertIsNone(logreader.parse_line("[A11yVR] no kind"))

	def test_route_matches_the_node_bridge(self):
		r = lambda tag, text="Words.": logreader.route({"tag": tag, "now": False, "text": text})  # noqa: E731
		self.assertEqual(r("say"), "say")
		for tag in ("poster", "cube", "lab", "sort", "theatre", "tour"):
			self.assertEqual(r(tag), "braille", tag)
		self.assertEqual(r("theatre", "Test: pressing Start (style 2)."), "skip")
		self.assertEqual(r("tour", "probe layers: ..."), "skip")
		self.assertEqual(r("settings", "speech on (saved)"), "skip")

	def test_deduper_drops_a_quick_repeat_only(self):
		c = Clock()
		d = logreader.Deduper(1.5, clock=c)
		self.assertTrue(d.fresh("a"))
		c.t = 1.0
		self.assertFalse(d.fresh("a"))
		c.t = 1.1
		self.assertTrue(d.fresh("b"))
		c.t = 3.0
		self.assertTrue(d.fresh("b"))


class History(unittest.TestCase):
	def test_lists_newest_first_with_labels_and_escapes_the_words(self):
		page = logreader.history_html([
			("10:00", "say", "Lobby. People arrive here."),
			("10:01", "poster", "Welcome <b>all</b> & friends"),
		])
		self.assertIn("<h1>What the A11yVR world said</h1>", page)
		self.assertLess(page.index("Poster: Welcome"), page.index("Lobby."))
		self.assertIn("<li>10:01 Poster: Welcome &lt;b&gt;all&lt;/b&gt; &amp; friends</li>", page)
		self.assertIn("<li>10:00 Lobby. People arrive here.</li>", page)


class Follow(unittest.TestCase):
	def setUp(self):
		self.dir = tempfile.mkdtemp(prefix="a11yvr-")
		self.clock = Clock()

	def write(self, name, data, mode="ab"):
		with open(os.path.join(self.dir, name), mode) as f:
			f.write(data if isinstance(data, bytes) else data.encode("utf-8"))

	def test_waits_for_a_log_then_reads_only_new_whole_lines(self):
		f = logreader.LogFollower(self.dir, clock=self.clock)
		self.assertEqual(f.poll(), [])
		self.write("output_log_2026-12-17_10-00-00.txt", "old line\n")
		self.assertEqual(f.poll(), [])  # the first log is read from its end
		self.write("output_log_2026-12-17_10-00-00.txt", "one\r\ntw")
		self.assertEqual(f.poll(), ["one"])
		self.write("output_log_2026-12-17_10-00-00.txt", "o\n")
		self.assertEqual(f.poll(), ["two"])

	def test_a_character_split_between_reads_comes_out_whole(self):
		self.write("output_log_a.txt", "")
		f = logreader.LogFollower(self.dir, clock=self.clock)
		f.poll()
		word = "Café\n".encode("utf-8")
		self.write("output_log_a.txt", word[:4])
		self.assertEqual(f.poll(), [])
		self.write("output_log_a.txt", word[4:])
		self.assertEqual(f.poll(), ["Café"])

	def test_moves_to_a_newer_log_from_its_start_never_to_an_older_one(self):
		self.write("output_log_2026-12-17_10-00-00.txt", "start\n")
		f = logreader.LogFollower(self.dir, clock=self.clock)
		f.poll()
		self.write("output_log_2026-12-17_11-00-00.txt", "restarted\n")
		self.clock.t = 2.0
		self.assertEqual(f.poll(), ["restarted"])
		self.write("output_log_2026-12-17_09-00-00.txt", "older\n")
		os.utime(os.path.join(self.dir, "output_log_2026-12-17_09-00-00.txt"), (1e10, 1e10))  # newest by time
		self.clock.t = 4.0
		self.assertEqual(f.poll(), [])
		self.assertTrue(f.current.endswith("11-00-00.txt"))

	def test_a_log_cut_short_is_read_again_from_its_start(self):
		self.write("output_log_a.txt", "a long first line\n")
		f = logreader.LogFollower(self.dir, clock=self.clock)
		f.poll()
		self.write("output_log_a.txt", "new\n", mode="wb")
		self.assertEqual(f.poll(), ["new"])


def stub_nvda():
	"""Stand-ins for the NVDA modules the add-on imports. Returns a record of what it did."""
	rec = types.SimpleNamespace(said=[], brailled=[], cancels=0, front="vrchat", help=False, pages=[])

	def mod(name, **attrs):
		m = types.ModuleType(name)
		m.__dict__.update(attrs)
		sys.modules[name] = m
		return m

	class Fg:
		@property
		def appModule(self):
			return types.SimpleNamespace(appName=rec.front)

	class GlobalPlugin:
		def __init__(self):
			pass

		def terminate(self):
			pass

	class Timer:
		def __init__(self, fn):
			self.fn = fn

		def Start(self, ms):
			pass

		def Stop(self):
			pass

	class KeyboardInputGesture:
		def __init__(self, vk, command):
			self.vkCode = vk
			self.shouldReportAsCommand = command

		def _get_speechEffectWhenExecuted(self):
			return "cancel"

		speechEffectWhenExecuted = property(_get_speechEffectWhenExecuted)

	def cancel():
		rec.cancels += 1

	mod("api", getForegroundObject=lambda: Fg())
	mod("braille", handler=types.SimpleNamespace(message=rec.brailled.append))
	mod("globalPluginHandler", GlobalPlugin=GlobalPlugin)
	mod("inputCore", manager=type("Manager", (), {"isInputHelpActive": property(lambda self: rec.help)})())
	mod("speech", cancelSpeech=cancel)
	def browseable(message, title=None, isHtml=False, closeButton=False):
		rec.pages.append((title, isHtml, closeButton, message))

	mod("ui", message=lambda text: rec.said.append(text) or rec.brailled.append(text), browseableMessage=browseable)
	mod("wx", PyTimer=Timer)
	mod("keyboardHandler", KeyboardInputGesture=KeyboardInputGesture)
	mod("logHandler", log=types.SimpleNamespace(exception=lambda *a, **k: None))
	mod("scriptHandler", script=lambda **k: (lambda fn: fn))
	return rec


class AddOn(unittest.TestCase):
	def setUp(self):
		self.rec = stub_nvda()
		sys.modules.pop("a11yvr", None)
		self.addon = importlib.import_module("a11yvr")
		self.dir = tempfile.mkdtemp(prefix="a11yvr-")
		self.log = os.path.join(self.dir, "output_log_a.txt")
		open(self.log, "wb").close()
		self.plugin = self.addon.GlobalPlugin()
		self.plugin._follower = logreader.LogFollower(self.dir)
		self.plugin._tick()

	def tearDown(self):
		self.plugin.terminate()

	def lines(self, *lines):
		with open(self.log, "ab") as f:
			f.write(("\n".join(lines) + "\n").encode("utf-8"))
		self.plugin._tick()

	def test_speaks_say_lines_and_brailles_panel_words_only(self):
		self.lines(
			"2026.12.17 10:00:00 Log - [A11yVR say] Lobby. People arrive here.",
			"x [A11yVR poster] Welcome. Words on the poster.",
			"x [A11yVR theatre] Test: pressing Start (style 2).",
			"x [Behaviour] OnPlayerJoined SomeoneElse",
			"x [A11yVR settings] speech on (saved)",
		)
		self.assertEqual(self.rec.said, ["Lobby. People arrive here."])
		self.assertEqual(self.rec.brailled, ["Lobby. People arrive here.", "Welcome. Words on the poster."])
		self.assertEqual(self.rec.cancels, 0)

	def test_say_now_cuts_off_and_quick_repeats_are_dropped(self):
		self.lines("x [A11yVR say] East wing.", "x [A11yVR say] East wing.", "x [A11yVR say!] Your vote for A counts.")
		self.assertEqual(self.rec.said, ["East wing.", "Your vote for A counts."])
		self.assertEqual(self.rec.cancels, 1)

	def test_letter_keys_and_shift_keep_speech_going_only_in_vrchat(self):
		K = sys.modules["keyboardHandler"].KeyboardInputGesture
		w, shift, arrow = K(0x57, False), K(0x10, True), K(0x26, True)
		self.assertIsNone(w.speechEffectWhenExecuted)
		self.assertIsNone(shift.speechEffectWhenExecuted)
		self.assertEqual(arrow.speechEffectWhenExecuted, "cancel")
		self.rec.front = "explorer"
		self.assertEqual(w.speechEffectWhenExecuted, "cancel")
		self.rec.front = "vrchat"
		self.rec.help = True
		self.assertEqual(w.speechEffectWhenExecuted, "cancel", "input help still interrupts")
		self.rec.help = False
		self.plugin.terminate()
		self.assertEqual(w.speechEffectWhenExecuted, "cancel", "turning the add-on off puts NVDA back as it was")

	def test_history_holds_spoken_and_braille_lines_and_opens_a_page(self):
		self.plugin.script_history(None)
		self.assertEqual(self.rec.said[-1], "The A11yVR world hasn't said anything yet.")
		self.assertEqual(self.rec.pages, [])
		self.lines("x [A11yVR say] Lobby.", "x [A11yVR tour] Stop 1. Welcome.", "x [A11yVR settings] speech on")
		self.plugin.script_history(None)
		title, is_html, close, page = self.rec.pages[-1]
		self.assertEqual((title, is_html, close), ("A11yVR history", True, True))
		self.assertIn("Tour: Stop 1. Welcome.", page)
		self.assertIn("Lobby.", page)
		self.assertNotIn("speech on", page)

	def test_history_opens_on_nvda_without_a_close_button(self):
		def old(message, title=None, isHtml=False):
			self.rec.pages.append((title, isHtml, False, message))

		sys.modules["ui"].browseableMessage = old
		self.lines("x [A11yVR say] Lobby.")
		self.plugin.script_history(None)
		self.assertEqual(self.rec.pages[-1][:3], ("A11yVR history", True, False))

	def test_status_says_where_it_is(self):
		self.lines("x [A11yVR say] Lobby.")
		self.plugin.script_status(None)
		self.assertEqual(self.rec.said[-1], "A11yVR is following VRChat's log. Last: Lobby.")


if __name__ == "__main__":
	unittest.main(verbosity=1)
