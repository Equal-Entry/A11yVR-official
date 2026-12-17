# Hear the A11yVR world with NVDA

VRChat doesn't work with screen readers. Its menus are silent, and worlds can't talk to NVDA. The A11yVR world
gets around part of this. It writes what it wants to say into a file on your own computer, and this small NVDA
add-on reads that file and speaks it in your own NVDA voice.

With the add-on, you hear:

- the name of each place you walk into, and a description of it the first time
- each new slide's text, during a talk
- notices, such as "Your vote for A counts"
- answers to the world's own keys, such as "where am I"

Posters, cubes and the tour guide already speak with a recorded voice in the world. With the add-on, their words
also appear on your braille display, if you use one.

VRChat's own menus stay silent. The add-on can only speak what the A11yVR world says.

## What you need

- A Windows computer, with NVDA 2024.1 or later.
- VRChat, installed and signed in, on the same computer, in desktop mode (no headset).
- The add-on file, from the
  [latest release](https://github.com/Equal-Entry/A11yVR-official/releases/latest): `a11yvr-<version>.nvda-addon`.

## Step 1: Install the add-on

1. Download the add-on file, for example to your Downloads folder.
2. With NVDA running, open the file: select it in File Explorer and press **Enter**.
3. NVDA asks whether you want to install the add-on. It warns you to install add-ons only from sources you
   trust, because this one doesn't come from NVDA's Add-on Store. Choose **Yes**.
4. When NVDA asks to restart, choose **Yes**.

To check that it's working, press **NVDA+Control+Shift+V**. NVDA should say "A11yVR is waiting for VRChat to
start", or, if VRChat is already running, "A11yVR is following VRChat's log".

## Step 2: Go into the world

Start VRChat in desktop mode and join the A11yVR world. When you arrive, NVDA says where you are.

These keys work anywhere in the A11yVR world:

| Key | What it does |
|---|---|
| **J** | Where am I: the place, the part of the hall and the way you're facing |
| **K** | Describes the place you're in again |
| **L** | Says your last answer again |
| **Enter** | Presses the button or seat straight ahead of you, within 4 meters |
| **?** (Shift and slash) | Lists these keys |

To move, use **W**, **A**, **S** and **D**. Turn with the mouse.

### Coming in the next world update

These keys are built and being tested. They will work once the next version of the world is published:

| Key | What it does |
|---|---|
| **1** or **2** | During a poll, chooses A or B. Then press **Enter**, or the same number again, to vote |
| **0** | During a poll, reads it again: the question, both choices, your vote and the counts |
| **G** | The guests near you, one per press, nearest first: name, which way they are, and their Description |

The Font Lab, a room off the hallway, will use 1, 2 and Enter to choose between two fonts. It is about how text
looks, so it needs some sight; walking in says so.

## Read back what the world said

Press **NVDA+Control+Shift+H** to open everything the world has said since NVDA started, newest first. It opens
as a page you read the same way as a web page, with your usual browse mode keys. It includes posters and the
tour guide's words. Use it to catch a slide's text you missed during a talk. Press **Escape** to close it and go
back to VRChat.

## How it works with your NVDA settings

- **Walking doesn't cut descriptions off.** NVDA normally stops speaking at every key press. While VRChat is
  in front, the add-on lets letter keys and Shift go through without stopping speech, so you can keep walking
  and listening. Arrow keys and Enter still stop speech. Your NVDA settings aren't changed, and everything works
  as usual in other programs.
- **Notices come first.** A notice, such as a vote result, cuts off whatever NVDA is saying.
- **Nothing leaves your computer.** The add-on reads only the A11yVR world's own lines from VRChat's log file on
  your computer, and sends nothing anywhere. The log also holds other players' names, which the add-on skips.

## If nothing is spoken

Press **NVDA+Control+Shift+V**.

- "Waiting for VRChat" means the add-on hasn't found VRChat's log yet. Check that VRChat is running on this
  computer.
- "Following" with "Nothing said yet" means the world hasn't said anything yet. Walk into another place, or
  press **J**.

If it still doesn't work, please
[tell us what happened](https://github.com/Equal-Entry/A11yVR-official/issues/new?template=barrier.yml).

## Turning it off

Open the NVDA menu (**NVDA+N**), then **Tools**, then **Add-on Store**. On the **Installed add-ons** tab,
select **A11yVR**, and choose **Disable** or **Remove**. NVDA asks to restart.

## For developers

The add-on is in [`addon/`](addon/). `logreader.py` follows VRChat's log and has no NVDA imports, so its tests
run on any computer:

```
python3 nvda-addon/test_addon.py
```

To build the `.nvda-addon` file (it runs the tests first when Python is installed):

```
node nvda-addon/build.js
```

The file is written to `nvda-addon/dist/`.
