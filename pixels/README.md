# Bad Apple, but every pixel is a web browser

1,000 separate [Blood Browsers](https://github.com/context-dot-dev/blood-browser) on one machine with 16 GB of memory and 8 vCPUs. Each has its own page and its own live connection. It gets a shade, repaints, and reports the colour it now shows.

| | Blood Browser 0.1.3 | Chrome headless shell 151 |
| --- | ---: | ---: |
| Browsers used for the picture | 1,000 (40x25) | 240 (20x12) |
| Most that started | 1,200, see below | 258, then under 512 MB was free |
| Whole song, live at 10 frames a second | 2,191,000 repaints, 0 wrong | 525,840 repaints, 0 wrong |

Some of the 2,191 live frames finished after the next one was due: 73 with Blood Browser, 907 with Chrome. No browser was lost in either.

* **1,200 Blood Browsers start but don't last.** That run froze the machine near the end of the song.
* **The film** is a second run. Every browser was screenshotted for every frame, and the film plays them at 15 frames a second. Capturing took about 0.17 s a frame.

## A real page

A tiny page is the easy case. This is [Lightpanda's demo shop](https://github.com/lightpanda-io/demo) and the React version of [TodoMVC](https://github.com/tastejs/todomvc), on 8 GB and 4 vCPUs with swap off. Every few browsers, all of them had to run a script that changes their page and answer within 5 seconds. The run ends at the first failure, or when less than 512 MB is free.

| | Blood Browser | Chrome headless shell |
| --- | ---: | ---: |
| One browser each, shop | 560 | 95 |
| One browser each, React app | 480 | 100 |
| One shared browser, separate sessions, shop | 900 | 280 and 275 |
| One shared browser, separate sessions, React app | 720 | 340 |

The two machines swapped browsers and gave the same counts. I added the 512 MB rule after the first try, because both machines froze without it. Those first runs are the two rows in the raw data that ended with "open over 20000 ms".

## A leak

Each `Runtime.evaluate` sent to Blood Browser keeps about 6 KB, even for the script `1`. `leak.mjs` shows it. The picture avoids this by letting pages repaint themselves.

## Limits

This shows how many fit, not how well they render the web. Memory is for these pages. Heavy sites use more, and the gap gets smaller.

Raw data is in [results/pixels](../results/pixels). Animation frames come from [bleov/bad-apple-frames](https://github.com/bleov/bad-apple-frames) and aren't copied here. The film has no music from the original. Run on InstaBox credits.
