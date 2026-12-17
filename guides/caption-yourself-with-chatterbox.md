# Caption Yourself at A11yVR with Chatterbox

**Last checked:** [DATE]

VRChat has no built-in captions for voice chat. At A11yVR we ask everyone who can to caption their own speech,
so guests who are Deaf or hard of hearing can read what you say.

Chatterbox is a free program that does this. It listens to your microphone, turns your words into text on your
own computer, and shows them in your **Chatbox**, the text bubble above your avatar. Nothing you say is sent
over the internet.

Setting up takes about 10 minutes.

## What you need

- A **Windows 10 or 11** computer, running VRChat on the desktop or with a PC VR headset.
- A **microphone**. A headset microphone close to your mouth works best.
- **Headphones.** Without them, Chatterbox hears other people through your speakers and captions their words as
  yours.

Chatterbox doesn't run on a standalone Quest or on a phone. If you join that way, you can still read everyone
else's captions, and you can type in the Chatbox.

## Step 1: Download Chatterbox

1. Go to the [Chatterbox 1.8.0 release page](https://github.com/netizen-kruze/Chatterbox/releases/tag/v1.8.0).
2. Download the file named **Chatterbox-1.8.0-win-x64.zip**.
3. Unzip it. Inside is a single file, **Chatterbox.exe**. There's no installer.
4. Make a new folder just for it, for example on your Desktop, and move **Chatterbox.exe** there. Don't leave it
   in Downloads or put it in Program Files: Chatterbox saves its files next to itself.

## Step 2: Turn on OSC in VRChat

OSC lets other programs on your computer send text to VRChat. Chatterbox needs it.

1. Start VRChat.
2. Open the **Action Menu**, the round menu of icons:
   - **On a computer, with no headset:** press **R**. Move the mouse toward an item to highlight it, then click.
   - **With a PC VR headset:** press down on the left controller's thumbstick.
3. Choose **Options**, then **OSC**, then **Enabled**.
4. If Windows asks "Do you want to allow public and private networks to access this app?" for VRChat.exe, choose
   **Allow**.
5. Close the Action Menu. On a computer, press **R** again.

You only need to do this once. VRChat remembers it.

## Step 3: Start Chatterbox

1. Double-click **Chatterbox.exe**.
2. If Windows shows "Windows protected your PC", choose **More info**, then **Run anyway**. This appears because
   the program isn't signed by a company.
3. The first time, Chatterbox asks you to pick a speech model. Choose **Best quality** (about 670 MB) if you can.
   Choose **Quick start** (about 33 MB) if your internet is slow.
4. On the **Captions** screen, check that the **Microphone** menu shows the microphone you'll speak into. On our
   first test it picked the computer's built-in microphone instead of a Bluetooth headset.

## Step 4: Choose the Parakeet engine

1. In Chatterbox, select **Models** on the left.
2. Under **Recognition engine**, choose **Parakeet**. It's fast on any computer, with no graphics card needed.
3. If Parakeet isn't downloaded yet, scroll down to **NVIDIA Parakeet TDT 0.6B v2 (int8)** (about 660 MB) and
   press **Download**. If a row named **Parakeet engine (ONNX runtime)** still says **Download** after that, press
   it too. Parakeet needs both. You don't need to restart.
4. If captions are already running, go to **Captions**, press **Stop captions**, then **Start captions**. A new
   engine only takes over when captions start. The top of the window should now name Parakeet.

Why: on a computer with an NVIDIA graphics card, **Best quality** may pick the other engine, **Whisper**. Whisper
is slow until its graphics card add-on is installed and Chatterbox is restarted. You'll know it's too slow if the
top of the window shows a red **falling behind** message, such as "falling behind 27.2x, 11.7 s late".

## Step 5: Test your captions

1. Select **Captions** on the left, then press **Start captions**.
2. Say a sentence. Your words should appear in the Chatterbox window and above your avatar in VRChat, a moment after you
   finish speaking.

## Restarting Chatterbox

Closing the window with the **X** doesn't quit Chatterbox. It keeps running in the system tray, by the clock.
When Chatterbox says to restart it:

1. Find the Chatterbox icon in the system tray. If you don't see it, select the small up arrow by the clock.
2. Right-click the icon and choose **Exit**.
3. Double-click **Chatterbox.exe** again.

## Tips for the meetup

- **Muting in VRChat doesn't stop your captions.** Chatterbox keeps typing what you say into your Chatbox, even
  when you're muted in VRChat, so everyone nearby can still read it. To stop it, go to Chatterbox and press
  **Stop captions**. Press **Start captions** when you're ready to talk again.
- **Names come out wrong.** Chatterbox may misspell names like "Meryl". To help, open **Settings** and turn on
  **Recognize player names**. It helps with the names of players in the same world as you, and takes effect the
  next time you start captions. If a name still comes out wrong, type it in the Chatbox.
- **Captions aren't your voice.** If VRChat is set to push to talk, people only hear you while you hold **V**,
  but they can read your captions either way. To change it, press **Esc**, select the speaker icon in the row at
  the bottom, scroll down to **Microphone**, and set **Microphone Behavior** to **Toggle**.
- **Close other heavy programs.** Chatterbox works hardest while you talk. Video calls and other big programs
  running at the same time can make captions fall behind.
- **Use one caption program at a time.** Only one program can write to your Chatbox.
- **Captions show for you only.** Chatterbox captions the person running it. Other guests need their own copy.
- **See everyone's Chatbox.** In VRChat, press **Escape**, select your name, then **Settings**, **Accessibility**,
  and **Chatbox**. Set it to show Chatboxes from everyone, not only friends, so you can read other guests.

## Need help?

Ask a host at the meetup. In the A11yVR world, the **Ask a host** button in the lobby lets a host know you need
help.
