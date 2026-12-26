# Easy SciTech

A tech and science news website that updates itself every 3 hours.

- `config.json`: website name, address and contact email
- `content/sources.json`: news sources
- `content/timeline.json`: big events for the year, decade and century pages
- `content/glossary.json`: easy word meanings
- `content/more.json`: the "More stories" buttons at the end of each page
- `data/`: saved stories (the robot fills this, do not edit)
- `build.py`: collects the news and makes the pages
- `art.py`: the drawings, and the words that choose them

Run by hand: `python3 build.py`

Visitor counter: put your GoatCounter code in `config.json` under `goatcounter`. Leave it empty to turn the counter off.

Articles: one `.md` file for each article in `content/articles`. The file name becomes the page address.
