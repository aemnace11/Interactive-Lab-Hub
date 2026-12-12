# Which Bin?

**Achilles Emnace**

Which Bin? is a sorting station that tells you which NYC bin your trash goes in. Set an item on the plate inside the box, and a needle swings to **Compost, Paper, Bottles & cans, or Trash**. If it isn't sure, it asks you a yes/no question.

![PHOTO: the finished station](images/final_front.jpg)

## 1. Project plan

### Big idea

NYC splits waste into four bins, and every resident is now required to separate compost from trash, with fines for buildings that don't. The rules get confusing fast. A greasy pizza box goes in compost, a milk carton goes with bottles and cans, and a paper cup only goes in paper if it's empty. Which Bin? sits next to a set of bins, in an office, dorm or lobby, and answers the question for you.

### Timeline

- **Week of Nov 9:** First concept, Korra's Smart Tower, a cat toy.
- **Week of Nov 23:** Switched to Which Bin? so I could test it with people, and designed the first 3D model.
- **Week of Nov 30:** Built a cardboard prototype, trained the first model and got the whole loop working for the functional check-off. Then I tried 3D printing the final enclosure. When the print failed, I switched to foam board and redesigned the top after feedback from a friend.
- **Week of Dec 7:** Finished the final build, retrained the model inside it and presented at the final show.

### Parts

- Raspberry Pi 5
- Logitech C270 webcam
- Adafruit Mini PiTFT screen
- SparkFun Servo pHAT and a micro servo for the needle
- 2 SparkFun Qwiic buttons (green and red)
- USB LED strip
- Foam board and hot glue
- 3D-printed dial and needle
- A printed gray plate as the camera's background

### Fall-back plan

- If the model mixed up two materials, the station would ask a yes/no question. This ended up in the final design.
- If the 3D-printed enclosure failed, I'd build it from cardboard or foam board. I needed this one.
- If the needle wasn't ready, the screen would show the bin on its own.
- If the Qwiic buttons didn't work, I'd use the buttons built into the PiTFT.

## 2. Functioning project

### What it does

1. You set an item on the gray plate inside the box and pull your hand out.
2. The needle gives a quick wiggle while the camera takes a look. Then it swings to the bin, and the screen shows the bin and what it thinks the item is.
3. If it isn't sure, or the item is cardboard, the screen asks a yes/no question. While it waits for your answer, the green and red buttons pulse and the needle slowly sways back and forth, so it's clear the station is waiting on you. Green is yes, red is no.
4. If nobody answers, it says Trash, so nothing wrong ends up in the recycling.
5. When you take the item out, the needle goes back to the middle.

### How it works

- A webcam under the lid looks down at the plate, and an LED strip keeps the lighting the same every time.
- The Pi runs an image classifier (Ultralytics YOLO26 nano) that I trained on my own photos of trash, taken inside the box. It recognizes 11 materials plus an empty plate.
- Each material maps to a bin. When the model is at least 80% sure, the needle points right away. Otherwise it asks a question that separates its top two guesses, like "Did it hold a drink or soup?" for a carton that might be cardboard. Cardboard always gets "Any food or grease on it?"
- The needle and buttons show what the station is doing: a quick wiggle while it scans, then a slow sway with pulsing buttons while it waits for an answer.
- Every scan is logged so I can review it after user testing.

| Material | Bin |
| --- | --- |
| Food, napkins | Compost |
| Paper, cardboard, paper cups | Paper |
| Cartons, metal, glass, hard plastic | Bottles & cans |
| Soft plastic (bags, wrappers), foam | Trash |

Model accuracy on test objects it never trained on: [FILL IN]

### Decision flow

```mermaid
flowchart LR
    A[Item set on the plate] --> B[Picture stops changing]
    B --> C[Model votes over 5 frames]
    C --> D{80 percent sure or more?}
    D -- yes --> F[Needle points at the bin]
    D -- no --> E[Asks a yes/no question: buttons pulse, needle sways]
    E -- answered --> F
    E -- no answer --> G[Needle points at Trash]
    F --> H[Item removed, needle returns to center]
    G --> H
```

### Wiring

```mermaid
flowchart LR
    Pi[Raspberry Pi 5] -- GPIO header --> TFT[Mini PiTFT]
    TFT -- Qwiic --> R[Red button]
    R -- Qwiic --> G[Green button]
    G -- Qwiic --> S[Servo pHAT]
    S -- channel 0 --> M[Servo and needle]
    Pi -- USB --> Cam[C270 webcam]
    P1[USB-C power] --> Pi
    P2[USB-C power] --> S
    P3[USB power] --> LED[LED strip]
```

The Servo pHAT sits at the end of the Qwiic chain and has its own USB-C power for the servo.

### Demo videos

**Full demo:** [PASTE LINK]

## 3. Documentation of design process

**Choosing the idea.** My first concept was Korra's Smart Tower, a cat toy. The project had to be tested with people, so I switched to Which Bin?, something classmates could actually try.

![SKETCH: concept sketches](images/sketches.jpg)

**First design.** I modeled a wall-mounted station with a ledge to set items on and a needle dial. I realized the open sides would let room light change every photo, which would throw off the model, so I moved to an enclosed box with its own lighting.

![RENDER: first 3D model](images/v1_model.png)

**Cardboard prototype.** I built a cardboard box with the camera looking down at a gray plate and an LED strip inside. I tested a few camera heights with a printed focus chart and picked the one that was sharp but still fit a whole item. With this prototype I took my first training photos, trained the model and got the whole loop working for the functional check-off.

![PHOTO: cardboard prototype](images/v2_cardboard.jpg)

**Trying to 3D print it.** My plan was to 3D print the final enclosure as one piece, along with the dial and needle. The dial and needle came out fine, but the box failed partway through when the layers shifted. Reprinting would take many hours with the same risk of failing again. As a part-time student, I didn't have that time, so I switched to foam board.

![PHOTO: the failed print](images/v3_failed_print.jpg)

**Building with foam board.** I constructed a box from foam board with an opening on the front for placing items, and glued the gray plate to the floor. I made a lid that holds the LED strip and the camera underneath it.

![PHOTO: the foam-board box](images/v4_foam_box.jpg)

**Feedback that changed the design.** When I showed my 3D model to a friend, we realized that when you stand over the device, you can't see the Pi screen and the buttons at the same time. You'd have to crouch down. Standing over it is the natural position when putting trash in, especially on a lower table. So I built a slanted console at the front that angles the screen and buttons up toward the person.

![RENDER: the design before and after the slanted console](images/v5_console.png)

**Simplifying the top.** With the console added, the top had too many layers, and the instructions on the front just repeated what the screen says. I switched to a flat lid and removed the extra text.

**Final assembly.** I mounted the Pi upside down inside the console so its power cable would fit, and glued the buttons behind the console's front edge. I mounted the servo behind the printed dial, attached the needle and calibrated it to point at each bin. I ended up using a different LED strip, so I retook the training photos inside the finished box and retrained the model.

![PHOTO: inside the console](images/v6_console_inside.jpg)

## 4. Code and design files

All the code that runs on the Pi is in [`code/`](code/). The 3D print files and printable art are in [`cad/`](cad/).

| File | What it does |
| --- | --- |
| `whichbin.py` | Runs the station |
| `config.py` | Materials, bins, questions and settings |
| `rules.py` | Picks the bin or the question to ask |
| `camera.py` | Sets up and locks the camera |
| `capture.py` | Takes training photos |
| `train.py` | Trains the model |
| `hardware.py` | Controls the needle and buttons |
| `screen.py` | Draws what the screen shows |
| `report.py` | Summarizes logged scans for user testing |

**To recreate it:**

1. Build the box, lid and console from foam board, and print the dial and needle from `cad/`.
2. Wire it as shown in the wiring diagram above.
3. Install the software and stop the course's screen service:

```bash
pip install ultralytics ncnn opencv-python numpy pillow smbus2 adafruit-blinka adafruit-circuitpython-rgb-display
sudo systemctl stop piscreen.service
```

4. Lock the camera, take photos, train and run:

```bash
python camera.py --lock        # empty box, lights on
python capture.py food         # repeat for each material
python train.py
python hardware.py dial        # check the needle
python whichbin.py             # run the station
```

## 5. Testing

**User testing video:** [PASTE LINK]

![PHOTO: someone using the station](images/test_1.jpg)

### User testing

- **Design review:** a friend looked at my 3D model, which led to the slanted console (see the design process above).
- **Final show:** the show was science-fair style. People walked up, picked an item from a pile of test trash I brought, set it on the plate and watched the needle. When it asked a question, they answered with the buttons. Every scan was logged.
- **Results:** [FILL IN: how many people tried it, how many scans, how many questions it asked, and how many landed in the right bin]

### User feedback

- "Amazing application. No one knows where to put their trash."
- It should be more of a game, so people want to use it more.
- It was too high for shorter people. All the low tables were taken, so I was on a high table. Shorter people couldn't see the screen or the question, so they pressed the buttons thinking they were for confirming whether the bin was right.

### What I'd change next

- **Make it work at any table height.** The console was angled for someone standing over a low table. Next time I'd make the angle adjustable, or show the question up by the dial where everyone can see it.
- **Label the buttons.** I'd print YES and NO on them and only light them up when there's a question, so nobody mistakes them for "confirm."
- **Make it a game.** After the needle lands, the screen would ask "Did you guess right?" and keep score, so people want to try another item.
