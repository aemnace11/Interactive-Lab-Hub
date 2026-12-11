# Final Project

## Which Bin?

**Achilles Emnace** Interactive Device Design, Cornell Tech, Fall 2026

Which Bin? is a sorting station for New York City's four waste bins. You set something you're about to throw out on the plate inside the box, and a needle swings to the bin it goes in: **Compost, Paper, Bottles & cans, or Trash**. If the camera can't tell (like whether a pizza box is greasy), the screen asks a yes/no question and you answer with a green or red button.

![PHOTO: the finished station, front view](images/final_front.jpg)

**Demo video:** [PASTE LINK]
**User testing video (final show):** [PASTE LINK]

Each numbered section below matches a line of the final project rubric.

---

## 1. Planning

My first concept was **Korra's Smart Tower**, an automatic cat toy for my cat. In late November I switched to **Which Bin?** for two reasons: the final project has to be tested with people, which is hard to do with a cat toy, and I wanted to build something more useful. 

My plan was to prototype in cardboard first, then 3D print the final station. 

**How it went:**

- **Week of Nov 9:** Proposed Korra's Smart Tower.
- **Late November:** Switched to Which Bin? and made the first 3D model, a wall-mounted station with a scan ledge and a needle dial.
- **Week of Nov 30:** Built a cardboard light box, picked the camera height with a focus-chart test, trained the first model and got the whole loop working for the functional check-off. [FILL IN: what the TA said]
- **Early December:** Started 3D printing the final station. The dial panel and needle came out fine, but the one-piece box failed partway through, so I built the body from foam board instead of reprinting. A friend's feedback on the 3D model led to the slanted console, and I simplified the top into a flat lid.
- **Week of Dec 7:** Finished the assembly, retrained the model inside the finished booth and presented at the final show.
- **After the show:** Wrote this documentation.

My concept had a fallback for each risky part. Two of them ended up mattering:

| Risk | Fallback | Did I need it? |
| --- | --- | --- |
| The model mixes up two materials | Ask a yes/no question for that pair | Yes, it's part of the final design |
| The printed enclosure fails | Cardboard or foam-board box | Yes, the big print failed |
| The needle isn't ready | Show the bin on the screen only | No |
| The Qwiic buttons don't work | Use the PiTFT's own buttons | No |

## 2. Project selection: topic, motivation and user experience

**The problem.** NYC sorts waste into four streams: compost, paper, metal/glass/plastic/cartons, and trash. Separating compost from trash became required for every NYC resident in October 2024, with a grace period that ended April 1, 2025. Since then, buildings can be fined $25 to $300 per violation, depending on the building's size and how many times it's happened ([NYC 311](https://portal.311.nyc.gov/article/?kanumber=KA-02030)).

The rules are easy until you're holding something weird:

- A greasy pizza box goes in **compost**, but a lightly soiled one can go in **paper** ([DSNY compost](https://www.nyc.gov/site/dsny/collection/residents/curbside-composting.page), [DSNY paper](https://www.nyc.gov/site/dsny/collection/get-rid-of/mixed-paper-cardboard.page)).
- A milk carton goes with **bottles and cans**, not paper ([DSNY](https://www.nyc.gov/site/dsny/collection/get-rid-of/metal-glass-plastic-cartons.page)).
- A paper coffee cup goes in **paper**, but only if it's empty and dry.
- Napkins and paper towels can't go in paper. They're **compost**.

One of the first comments I got at the show was "no one knows where to put their trash," which is pretty much the whole pitch.

**Who it's for.** Anyone standing at a shared set of bins with something in their hand: an office pantry, a dorm kitchen, a building lobby, a campus lounge. It's meant to sit on a low table or counter next to the bins, so you're standing over it when you drop something in.

**How you use it.**

1. Set the item on the gray plate inside the box and pull your hand out.
2. The needle wiggles while the camera looks (about a second).
3. The needle swings to the bin, and the screen shows the bin and what it thinks the item is.
4. If it isn't sure, or the item is cardboard, the screen asks a yes/no question and both buttons pulse. Green is yes, red is no.
5. If nobody answers within 30 seconds, it says Trash, so a bad guess never ends up in the recycling.
6. Take the item out and the needle goes back to the middle.

**What I was going for:** the right bin, an answer in about two seconds, asking instead of guessing when it's unsure, a screen and buttons you can see from where you're standing, no electronics visible from the front, and a needle you can read from a few feet away.

## 3. Exploration of ideas 

![SKETCH 1: FILL IN caption](images/sketch_1.jpg)
![SKETCH 2: FILL IN caption](images/sketch_2.jpg)
![SKETCH 3: FILL IN caption](images/sketch_3.jpg)
![SKETCH 4: FILL IN caption](images/sketch_4.jpg)

[FILL IN: a few sentences in your own words about what you were exploring in these sketches]

## 4. How the project evolved

**Cardboard light box** I built a quick cardboard box with the camera looking down at a gray plate and an LED strip inside. To pick the camera height, I printed a focus chart and compared heights, and 30 cm was sharp enough while still fitting a whole item. With this rig I took the first training photos, trained the first model and got the full loop working: item in, bin on the screen, and a grease question for cardboard. This was my functional check-off.

![PHOTO: cardboard light box](images/v2_cardboard_box.jpg)
![PHOTO: camera height test sheet](images/heights_sheet.jpg)

**Check-off video:** [PASTE LINK]

**The plan: 3D print it** From the start, the plan was to 3D print the final station. The cardboard box was flimsy and the camera looked a little soft at 30 cm, so I designed a one-piece printed light box with the camera about 20 cm up, plus a printed dial panel and needle. The dial panel and needle came out fine. The box didn't: about 45 mm into the print, the layers shifted and ruined the walls.

![PHOTO: the failed print](images/v3_failed_print.jpg)
![PHOTO: the printed dial panel and needle](images/v3_dial_parts.jpg)

**5. Switching to foam board** Reprinting the box would have taken many more hours, with the same risk of failing again. As a part-time student commuter, I didn't have that kind of time to stay on campus, so I built the body out of 3/16 in foam board instead and kept the printed dial panel and needle. I also kept the camera at 30 cm, the height my training photos were taken at. At first I planned to reuse the clean top of the failed print as a cap on the foam-board body.

**6. A friend's feedback: the slanted console** When I showed my 3D model to a friend, we realized that when you stand over the device, you can't see the Pi screen and the buttons at the same time. You'd have to crouch down. Standing over it is the natural position when you're putting trash inside, especially with the station on a lower table. So I moved the screen and buttons into a slanted console at the front. The screen sits in the sloped face and the buttons sit right below it, both angled up toward someone standing over the box.

![RENDER: 3D model before the console](images/v5_before_console.png)
![RENDER: 3D model with the slanted console](images/v5_console.png)

**7. Simplifying the top** With the console added, the top of the box had too many layers: the printed cap, the console and the dial. The instruction text on the front also just repeated what the screen says. I dropped the cap for a flat foam-board lid with a frame underneath that holds the LED strip and the camera, and I took the instruction text off.

![RENDER: final 3D model](images/v6_final_model.png)
![PHOTO: the finished station](images/final_front.jpg)

**9. The show** The console was designed for a lower table, where you stand over the box. At the show all the low tables were taken, so I ended up on a high table. Shorter people were looking at the screen from below and couldn't read it. That's the main thing I'd fix next (section 8).

## 5. Final design and how it works

![PHOTO: front](images/final_front.jpg)

### What's in it

| Part | Job |
| --- | --- |
| Raspberry Pi 5 | Runs the camera, the model and all the logic |
| Logitech C270 webcam | Hangs from the lid and looks straight down at the plate from 30 cm |
| USB LED strip | Lights the inside of the box the same way every time |
| 3/16 in foam board + a printed gray plate | The box, lid and console, and a plain background for the camera |
| Adafruit Mini PiTFT 1.14" | Shows the result and the yes/no questions |
| SparkFun Servo pHAT + 9g micro servo | Moves the needle |
| 2 SparkFun Qwiic Buttons (green and red) | Yes and No. Their lights pulse when there's a question |
| 3D-printed dial panel and needle | The dial with the four bins |

### How it's laid out

- The **box** is a foam-board booth with an opening in the front where you put the item. The gray plate is glued to the floor.
- The **lid** sits on top. Under it there's a 20 mm frame with the LED strip around the inside, and the camera hangs from the middle.
- The **console** is a small slanted box at the front of the lid. The PiTFT shows through a window in its sloped face, the two buttons sit in the lip right below it, and the Pi and Servo pHAT are hidden inside. The slant is there so someone standing over the box can see the screen and the buttons at the same time.
- The **dial** stands behind the console on the lid's center line, with the servo glued in behind it.
- **Cables:** the camera cable comes up through one hole in the lid, and all the power cables leave out the back.

### Wiring

```mermaid
flowchart LR
    Pi[Raspberry Pi 5] -- GPIO header --> TFT[Mini PiTFT]
    TFT -- Qwiic --> R[Red button 0x6E]
    R -- Qwiic --> G[Green button 0x6F]
    G -- Qwiic --> S[Servo pHAT 0x40]
    S -- channel 0 --> M[Servo and needle]
    Pi -- USB --> Cam[C270 webcam]
    P1[USB-C power] --> Pi
    P2[USB-C power] --> S
    P3[USB power] --> LED[LED strip]
```

The Servo pHAT isn't on the GPIO header. It sits at the end of the Qwiic chain so the PiTFT can keep the header, and it gets its own USB-C power for the servo. The code tells the buttons apart by their address, so their order in the chain doesn't matter.

### What happens during a scan

```mermaid
flowchart LR
    A[Item set on the plate] --> B[Picture stops changing]
    B --> C[Model votes over 5 frames]
    C --> D{80 percent sure or more?}
    D -- yes --> F[Needle points at the bin]
    D -- no --> E[Screen asks a yes/no question, buttons pulse]
    E -- answered --> F
    E -- no answer in 30 s --> G[Needle points at Trash]
    F --> H[Item taken out, needle goes back to center]
    G --> H
```

1. **Waits for a still picture.** It watches the plate and waits until something new is there and the picture stops changing (about 0.4 s), so a hand moving in and out doesn't trigger a scan.
2. **Looks five times.** It runs the model on five frames and averages them.
3. **Adds up by bin.** Each material belongs to a bin, so the material scores add up into bin scores (paper, cardboard and paper cup all count toward Paper).
4. **Answers or asks.** At 80% or more for one bin, it answers. Below that, it asks a question picked for its top two guesses. Cardboard always gets "Any food or grease on it?" because a camera can't really see grease.
5. **Logs it.** Every scan is saved with its photo, the model's scores and the answer. `report.py` reads this log for user testing.

| Material class | Bin |
| --- | --- |
| food, napkin | Compost |
| paper, cardboard (always asks about grease), paper cup | Paper |
| carton, metal, glass, rigid plastic | Bottles & cans |
| soft plastic (bags, chip bags), foam | Trash |
| empty | Nothing on the plate |

Some of the questions it can ask (the full list is in `code/config.py`):

| When | Question | Yes | No |
| --- | --- | --- | --- |
| Any cardboard | Any food or grease on it? | Compost | Paper |
| Carton vs. cardboard | Did it hold a drink or soup? | Bottles & cans | Paper |
| Napkin vs. paper | Is it a napkin or paper towel? | Compost | Paper |
| Hard vs. soft plastic | Does it keep its shape when squeezed? | Bottles & cans | Trash |
| Plastic vs. paper cup | Is the cup plastic? | Bottles & cans | Paper |

### The model

- **Model:** the Ultralytics YOLO26 nano image classifier (`yolo26n-cls`), fine-tuned at 224 × 224 and exported to NCNN so it runs fast on the Pi's CPU.
- **Data:** photos I took myself with `capture.py`, inside the booth, with the camera's exposure and white balance locked. [FILL IN: number] photos of [FILL IN: number] different objects across 12 classes (11 materials plus an empty plate).

## 6. Functional interaction

**Demo video:** [PASTE LINK]

The station runs on its own, with no wizard. Everything happens on the Pi, and a person just sets items down and answers questions when asked. In the demo:

- **Banana peel:** the needle goes to Compost, no question.
- **Soda can:** Bottles & cans.
- **Greasy pizza box:** it sees cardboard and asks "Any food or grease on it?" Yes gives Compost. A clean piece with No gives Paper.
- **Milk carton:** Bottles & cans, not Paper.


## 7. Evidence of iteration

The story is in section 4. This is the short version of every change and what caused it.

| When | What I noticed | What I changed |
| --- | --- | --- |
| Late Nov | A cat toy can't be tested with classmates | Switched to Which Bin? |
| Nov 29 | An open, wall-mounted station lets room light in, and room light changes the photos | Enclosed light box with its own LED strip |
| Dec 1 | I needed a camera height that's sharp and still fits a whole item | Printed a focus chart, compared heights with `height_test.py` and picked 30 cm |
| Dec 2 | One class's photos were all saved as one object, which breaks the held-out split | Wrote `regroup.py` to split them by the pauses between photos; `capture.py` now reminds you to switch objects |
| Dec 2 | The PiTFT stayed on its boot screen with no error | This Pi's SPI setup leaves chip-select to the program, so `screen.py` drives CE0 itself |
| Dec 2 | Test runs read cardboard as food | More cardboard photos, and every cardboard item now gets the grease question |
| Dec 3 | The cardboard box was flimsy and the camera looked a little soft at 30 cm | Designed the planned 3D-printed station: a one-piece light box with the camera about 20 cm up, plus a printed dial panel and needle |
| Dec 3 | The check-off rig showed the bin on a tiny screen and left the Pi exposed | Added the needle dial and big green/red buttons, and hid the electronics |
| Dec 5 | The box print failed about 45 mm in with a layer shift. Reprinting meant many more hours with the same risk, and as a part-time student I didn't have that time | Built the body from foam board, kept the printed dial panel and needle, and kept the camera at 30 cm, the height the training photos were taken at |
| Dec 5–6 | Showing my 3D model to a friend, we realized that standing over the box, you couldn't see the screen and the buttons at the same time and had to crouch | Slanted console at the front, with the screen in the sloped face and the buttons right below it, angled up at someone standing over the box on a lower table |
| Dec 6 | With the console, the top had too many layers, and the instructions on the front repeated the screen | Swapped the printed cap for a flat foam-board lid with a frame for the LED strip and camera, and removed the instruction text |
| Dec 7 | The Pi's power plug wouldn't fit in the console with my USB-C cables | Mounted the Pi upside down, flipped the screen in `config.py` (`SCREEN_ROTATION`), moved the window on the face art and reordered the Qwiic chain |
| Dec 7 | No room for the printed button backers behind the console face | Hot-glued the button boards to the inside of the console's lip |
| Dec 7 | The LED strip I planned on was at my other apartment, so I used a cooler, whiter one | Re-locked the camera, took new training photos inside the finished booth and retrained |
| Dec 7 (show) | The console assumes a lower table, but I was on a high table and shorter people couldn't see the screen. People also wanted it to be more of a game | Planned changes in section 8 (not built yet) |

**Commit history:** [PASTE LINK]

## 8. Test with users

### What I wanted to find out

1. Do people understand the needle and the yes/no question?
2. Does it get real items right when real people place them?
3. Would people actually want to use it?

### Round 1: a friend looks at the 3D model (Dec 5–6)

Before I built the top of the station, I showed my 3D model to a friend. We realized that when you stand over the device, which is the natural position when you're putting trash inside on a lower table, you can't see the Pi screen and the buttons at the same time. You'd have to crouch down. That's why I switched to the slanted console, with the screen and buttons angled up toward the person standing over it (section 4, step 6).

![RENDER: the 3D model I showed my friend](images/v5_before_console.png)

### Round 2: the final show (Dec 7)

My original plan was two sit-down rounds of three people each, with fixes in between. Each person would sort ten tricky items on their own first, then with the station. After the print failed, the build ran right up to show day, so the final show became my main test with users.

The show was science-fair style. People walked up to my table, I gave a short intro, and they picked an item from my pile, set it on the plate and watched the needle. If a question came up, they answered it with the buttons. Every scan was logged with `python whichbin.py --tag SHOW`. [FILL IN: anything else about how visits went]

**Items I brought** [FILL IN: edit to match what you actually brought]

| Item | Correct NYC bin |
| --- | --- |
| Greasy pizza box piece | Compost |
| Clean cardboard | Paper |
| Used napkin | Compost |
| Paper coffee cup, empty, no lid | Paper |
| Milk or juice carton | Bottles & cans |
| Soda can | Bottles & cans |
| Plastic bottle | Bottles & cans |
| Chip bag | Trash |
| Plastic bag | Trash |
| Banana peel | Compost |

**Results.** [FILL IN: number] people tried it. Summary from `python report.py --tag SHOW --day 2026-12-07`:

| Scans | Questions asked | Yes | No | No answer | Unsure, said Trash | Median answer time | Median scan to result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [FILL IN] | [FILL IN] | [FILL IN] | [FILL IN] | [FILL IN] | [FILL IN] | [FILL IN] | [FILL IN] |

[FILL IN: how many scans landed in the right bin, from your video or notes]

**User testing video:** [PASTE LINK]

![PHOTO: someone trying the station](images/test_1.jpg)
![PHOTO: someone answering a question](images/test_2.jpg)

**Feedback I got**

- "Amazing application. No one knows where to put their trash."
- It should be more of a game, so people want to use it more.
- It was too high for shorter people. All the low tables were taken, so I ended up on a high table. From there, shorter people couldn't see the Pi's screen or the question. They pressed the buttons anyway because they thought the buttons were for confirming whether the category was right.

**What I learned**

- **The motivation held up.** The first comment was basically my problem statement.
- **The console only works at the height it was designed for.** I slanted it for someone standing over the box at a lower table, which is what my friend and I pictured in round 1. On a high table, shorter people saw the screen from below, and the question was hard to read.
- **Buttons need to explain themselves.** When people couldn't read the question, a green and a red button looked like "confirm" and "reject." That's a reasonable guess, and it means the buttons need to say what they do on their own.
- **Where it sits matters as much as how accurate it is.** I spent most of my time on the model and the box, and the biggest problem at the show was the table height.
- **A game fits naturally.** Using it already feels like a quiz: you guess, then the needle shows the answer. Keeping score would give people a reason to try another item.

### What I'd change next (round 3, not built)

I didn't get to another round of testing, so these changes are planned, not built:

| Problem | Change | How I'd test it |
| --- | --- | --- |
| Shorter people couldn't see the screen at a high table | Make the console's angle adjustable, or put the question up next to the dial where everyone looks, so it works on both low and high tables | Have people of different heights try it on a high and a low table |
| People pressed the buttons to "confirm" | Print YES and NO on the buttons, keep their lights off unless there's a question, and show a hint if someone presses with no question | Count how often people press with no question waiting |
| Make it a game | After the needle lands, ask "Did you guess right?" and keep a running score and streak, plus a count of items sorted today | See whether people try a second or third item |

## 9. Build it yourself

### Parts

- Raspberry Pi 5 + USB-C power supply
- Adafruit Mini PiTFT 1.14"
- SparkFun Servo pHAT + its own USB-C power supply
- 9g micro servo (I used the single-arm horn)
- 2 SparkFun Qwiic Buttons (green and red) + Qwiic cables
- Logitech C270 webcam
- USB LED strip [FILL IN: length]
- Two 20 × 30 in sheets of 3/16 in foam board, a hot glue gun and a craft knife
- The printed gray plate (`code/gray_plate.pdf`) and the printed art in `cad/`
- A 3D printer (I used a Creality K1 with ABS)

### Print

| File | Size (mm) | Notes |
| --- | --- | --- |
| `cad/whichbin_dial_panel.stl` | 140 × 32 × 134 | Print it standing on its foot |
| `cad/whichbin_needle.stl` | 13 × 77 × 2 | Print it face down |

`cad/whichbin_lightbox.stl` is the one-piece box from my original plan. It failed partway through, so it's in the folder as a record, not something to print.

### Cut (3/16 in foam board, white side in)

| Piece | Size (mm) | Notes |
| --- | --- | --- |
| Front | 197 × 330 | 157 × 190 opening at the bottom center, leaving 20 mm legs on each side |
| Back | 197 × 330 | Small cable slot |
| Sides (2) | 187 × 330 | Fit between the front and back |
| Base | 230 × 230 | |
| Lid | 197 × 197 | 30 × 20 mm cable hole, 75–95 mm back from the front edge |
| Lid frame | 2 × 185 and 2 × 175, all 20 tall | Glued under the lid |
| Console lip | 187 × 36 | Holds the two buttons |
| Console face | 187 × 62 | Window for the PiTFT, tilted 30° |
| Console top | 187 × 17 | |
| Console back | 187 × 62 | Notch at the bottom for cables |
| Console sides (2) | 71 deep, 36 tall at the front, 67 tall at the back | Trace the template in the art PDF |

### Put it together

1. Hot glue the four walls into a box, white side in, then glue the box onto the base. Glue the gray plate print in the middle of the floor.
2. Glue the frame strips under the lid, 6 mm in from the edges so the frame drops just inside the walls. Stick the LED strip around the inside of the frame.
3. Tape the camera face down in the middle of the lid's underside so the lens ends up 30 cm above the plate. Run its cable up through the lid hole.
4. Build the console from the lip, face, top, back and the two sides. Glue on the face art with the window, and hot glue the button boards to the inside of the lip with the caps poking through.
5. Mount the Pi with the PiTFT behind the window. Mine had to go in upside down so the power plug would fit. If yours does too, set `SCREEN_ROTATION = 270` in `config.py` and use the flipped face art.
6. Put the Servo pHAT inside the console and connect the Qwiic chain: PiTFT, red button, green button, then the pHAT.
7. Glue the console onto the front of the lid, flush with the front and sides.
8. Glue the dial art onto the dial panel and cut out the center hole and the hole marked for the servo cable. Push the servo in from behind so its shaft comes through the center hole. Run its cable through the marked hole and the console's back notch, and plug it into the pHAT's channel 0 with the dark wire on GND.
9. Run `python hardware.py dial --angle 60` to center the servo, press the single-arm horn on pointing straight up, and glue the needle onto the horn. Then run `python hardware.py dial` and fix the direction or aim in `config.py` (`DIAL_REVERSE`, `DIAL_TRIM`, `DIAL_SPAN`).
10. Glue the dial panel's foot to the lid's center line, behind the console. Put the lid on and run all the power cables out the back.

![DRAWING: assembly steps](images/drawing_assembly.jpg)

### Software

I used the course's Lab 5 virtual environment, which already had Ultralytics, OpenCV and the PiTFT libraries, plus `smbus2` for the needle and buttons. On a fresh Pi, this should cover it:

```bash
cd "Final Project/code"
python -m venv .venv && source .venv/bin/activate
pip install ultralytics ncnn opencv-python numpy pillow smbus2 adafruit-blinka adafruit-circuitpython-rgb-display
```

The course's `piscreen.service` shows the IP address at boot and holds the PiTFT, so stop it first every time:

```bash
sudo systemctl stop piscreen.service
python hardware.py scan            # should list 0x40 (servo board), 0x6E and 0x6F (buttons)
python camera.py --lock            # empty box, LED on: lock exposure and white balance
python camera.py --snap            # crop.jpg is what the model sees
python capture.py food             # photos for one class (Enter = photo, n = next object, u = undo, q = quit)
python train.py                    # split by object, train, export to NCNN, check
python whichbin.py                 # run the station
python whichbin.py --tag P1        # same, but label the scans (for a user test)
python report.py --tag P1          # summary table of those scans
```

## 10. Code and files

| Folder | What's in it |
| --- | --- |
| [`code/`](code/) | Everything that runs on the Pi. [`code/README.md`](code/README.md) lists every command |
| [`cad/`](cad/) | STL files, the Python scripts that make them, the 3D booth model and cut sheet, and the printable art |
| [`booth/`](booth/) | Interactive 3D build guide (open `index.html`) |
| [`images/`](images/) | Photos, drawings and screenshots used in this README |

| File | What it does |
| --- | --- |
| `config.py` | Classes and their bins, the questions, and the camera, dial and training settings |
| `camera.py` | Finds the C270, locks its settings and crops the plate square |
| `capture.py` | Saves labeled training photos to `data/raw/<class>/` |
| `split.py` | Builds the train/val split with whole objects held out |
| `regroup.py` | Splits a class's photos back into objects if you forgot to switch objects while capturing |
| `train.py` | Trains `yolo26n-cls`, exports to NCNN and prints the check |
| `classifier.py` | Loads the model and averages its class scores over several frames |
| `rules.py` | Turns class scores into a bin and picks the yes/no question |
| `whichbin.py` | The live loop: wait for a still item, vote over 5 frames, ask if unsure, point the needle |
| `screen.py` | Mini PiTFT screens: idle, result and question |
| `hardware.py` | The needle (servo on the Servo pHAT) and the Qwiic buttons |
| `report.py` | Summarizes logged scans by tag for user testing |
| `height_test.py` | Photographs the focus chart at different heights |

## 11. Reflections

**What I learned**

- **Big prints are a time risk.** My whole plan depended on one long print, and when it failed there wasn't time to try again. As a part-time student, foam board was the right call. Next time I'd build the body from foam board from the start and save the printer for small parts like the dial and needle.
- **Show your design to someone early.** My friend and I caught the crouching problem just by looking at the 3D model, before I'd built anything. Without that, the screen and buttons would have been in the wrong place.
- **Design for more than one setup.** The slanted console fixed the problem for someone standing over a low table, and then the show put me on a high table. Something meant for the public has to work for people of different heights, at whatever table you get.
- **A vision model is only as good as its photos, and the photos depend on the box.** Every time the camera height or the light changed, I had to re-lock the camera and retake photos. If I did it again, I'd finish the enclosure first and train inside it last.
- **Asking beats guessing.** Some things a camera can't really see, like grease on cardboard. One yes/no question handles that, and it's honest about what the camera can't know.
- **Fit the physical parts early.** The Pi's power plug didn't fit in the console until I flipped the Pi upside down, which meant redoing the screen rotation and the face art on show day.

**What I wish I'd known at the start**

- Test with people earlier, even with the cardboard rig. My plan had two rounds before the show, and the build ate that time.
- Picture every place the station could end up, not just the one I had in mind. I didn't know I'd end up on a high table.
- When time is short, foam board and small prints are safer than one big print.

## 12. Contributions and tools

This was a solo project. 

## Sources

- [NYC 311: Separating compost from trash](https://portal.311.nyc.gov/article/?kanumber=KA-02030)
- [DSNY: Curbside composting](https://www.nyc.gov/site/dsny/collection/residents/curbside-composting.page)
- [DSNY: Mixed paper and cardboard](https://www.nyc.gov/site/dsny/collection/get-rid-of/mixed-paper-cardboard.page)
- [DSNY: Metal, glass, plastic and cartons](https://www.nyc.gov/site/dsny/collection/get-rid-of/metal-glass-plastic-cartons.page)
- [SparkFun: Pi Servo pHAT (v2) hookup guide](https://learn.sparkfun.com/tutorials/pi-servo-phat-v2-hookup-guide/hardware-overview)
