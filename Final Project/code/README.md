# Which Bin? — classifier kit

A camera looks down at a gray plate. Set one item on it and a needle points at its NYC bin
(Compost, Paper, Bottles & cans, Trash). When it isn't sure, the Mini PiTFT asks a yes/no question, answered with the green and red buttons
below it.

## Commands (on the Pi, in the Lab 5 venv)

```
sudo systemctl stop piscreen.service   # after every boot, before anything else
python height_test.py           # before building: compare camera heights on focus_chart.pdf
python camera.py --lock          # empty booth, lights on: lock exposure + white balance
python camera.py --snap          # save crop.jpg = what the model sees
python capture.py metal          # take photos for one class (Enter, n, u, q)
python train.py                  # split by object, train, export to NCNN, check
python hardware.py scan          # list I2C parts: 0x40 servo board, 0x6F / 0x6E buttons
python hardware.py dial          # needle: center, then each bin (--angle 60 to attach the horn)
python hardware.py buttons       # press test for the green / red buttons
python whichbin.py               # live: scan items, point the needle at the bin
python whichbin.py --tag P1      # same, labeling scans for user test participant P1
python report.py --tag P1        # summary table of P1's scans for the write-up
python whichbin.py --no-dial --no-buttons --no-screen   # terminal only
```

One-time install in the Lab 5 environment for the needle and buttons: `pip install smbus2`.

Qwiic chain: STEMMA QT port under the PiTFT -> green button (0x6F) -> red button (0x6E) -> Servo pHAT
(last, it has one port). Servo on channel 0. The Servo pHAT needs its own USB-C power.

## Files

| File | What it does |
| --- | --- |
| `config.py` | Classes and their bins, questions, camera and training settings |
| `camera.py` | Finds the C270, locks its settings, crops the plate square |
| `capture.py` | Saves labeled photos to `data/raw/<class>/` |
| `split.py` | Builds `data/split/train` and `data/split/val`, whole objects held out |
| `train.py` | Trains `yolo26n-cls`, exports `models/whichbin_ncnn_model`, prints the check |
| `whichbin.py` | Live loop: wait for a still item, vote over 5 frames, ask if unsure, show the bin |
| `rules.py` | Class probabilities to a bin, and which yes/no question to ask |
| `screen.py` | Mini PiTFT views: idle, result, and the yellow yes/no question with arrows down to the buttons. The PiTFT's own two buttons are ignored unless `config.py` has `PITFT_BUTTONS = True` |
| `hardware.py` | Needle (servo on the Servo pHAT) and the green / red Qwiic buttons, over I2C |
| `report.py` | Summarizes `data/scans/scans.jsonl` per participant tag for the user test write-up |
| `height_test.py` | Photographs the focus chart at each height and builds `heights/sheet.jpg` |
| `focus_chart.pdf` | Print for the height test: rulers plus 4, 2, 1 and 0.5 mm bars |
| `gray_plate.pdf` | Print for the scan plate |

Every live scan is saved to `data/scans/` with its probabilities, for retraining later.

The course's `piscreen.service` shows the IP address at boot and holds the PiTFT. While it runs,
one of its buttons powers the Pi off and the other reboots it, so stop it before anyone
presses a button. `screen.py` drives chip-select on CE0 because this Pi's SPI is set up with
`dtoverlay=spi0-0cs`; if the PiTFT stays on the boot screen with no error, check that line.
