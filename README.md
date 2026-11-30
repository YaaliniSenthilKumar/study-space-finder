# Study Space Finder

A small Python app with a window and buttons that helps Purdue students find a good study room, book a group room, and order coffee or a snack to their room.

## The Problem

It is hard to know which study spaces on campus are quiet and which are full before you walk there. This project shows how busy each study room usually is at any day and time, so students can pick a good place. It also lets them book a group room and order food from the shop in their building. It uses made-up counts, so no one is watched or tracked.

## How It Works

The home screen has three choices:

1. **Check availability:** Pick a building, a day, and a time. The app averages the past readings for that day and hour, then shows every room as a card marked Quiet, Filling up, or Full. "Find best space" shows a short summary of the best room.
2. **Book a room:** Pick a building, date, start time, and length. Every room is listed as Available, Already booked, or Walk-in only. Booking a room gives you a code (like RM-1234). No name is saved. You can cancel with the code.
3. **Order coffee or snacks:** Pick your building and room, then a shop in that building. Add items from the menu and place the order. A live countdown ticks down every second until it arrives, and a small box in the corner keeps showing it on every screen.

![System diagram](SystemDiagram.png)

## Tech Stack

- **Language:** Python 3
- **Libraries:** only the ones that come with Python: `tkinter` (the window and buttons), `csv`, `json`, `datetime`, `statistics`, `random`, and `unittest` (tests)
- **External tools:** none. Nothing needs to be installed.
- **Data storage:** plain files in the project folder
  - `spaces.json`: the 51 study rooms
  - `readings.csv`: fake hourly counts, made by `seed.py`
  - `shops.json`: the shops and menus (real Purdue shop names where I found them, made-up menus and prices)
  - `bookings.json`: room bookings (made automatically when a room is booked)

## Setup

You need Python 3 with `tkinter`. On a Mac, the installer from python.org includes it.

```
git clone https://github.com/YaaliniSenthilKumar/study-space-finder.git
cd study-space-finder
python3 seed.py
python3 main.py
```

`seed.py` makes `readings.csv` (fake data). Run it once before the first start.

### Example

1. Click **Check availability**.
2. Pick **Friday** and **1:00 PM**, then click **Show spaces**. Most rooms show as Filling up or Full. At **Friday 3:00 AM**, almost every room shows as Quiet.
3. Click **Find best space**. You get a summary like:
   `Best on Friday at 1:00 PM: <room name>`, how many people are usually there, how many seats are free, whether it has computers, and the next best room.
4. Click **< Home**, then **Order coffee or snacks**. Pick **PMU**, a room, and **Starbucks**. Add a Caffe Latte and click **Place order**. The countdown starts (for example `05:42`), and a small box with the same countdown stays in the bottom-right corner.

### Run the tests

```
python3 -m unittest discover
```

## Roadmap

- [x] Make fake busyness data (`seed.py`)
- [x] Work out Quiet, Filling up, or Full for each space
- [x] List all study spaces and filter by building
- [x] Suggest the best space and show a summary
- [x] Check busyness for any day and time
- [x] Build a window with buttons using tkinter
- [x] Book rooms with a code, and cancel with the code
- [x] Order coffee or snacks with a live countdown
- [x] Write tests for the main logic
- [ ] Show the busiest hours for each room
- [ ] Show a friendly message if a data file is missing
- [ ] Let students report how busy a space is right now

## Demo

Video walkthrough: [Watch the demo on YouTube](https://youtu.be/fTUej-fA5zI)
(If there is any issue understanding the fast-spaced talking, please use subtitles.)
