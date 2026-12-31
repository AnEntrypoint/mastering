# One page = one file `site/data/<slug>.json`

```json
{
 "slug": "bus-compression", "title": "Bus compression", "section": "dynamics",
 "summary": "One or two sentences: what it is and what it does to a finished mix.",
 "choose": "When this is the right choice. When it is not, and what to take instead.",
 "why": "Why it works, on the wave and on the ear.",
 "chains": [
  {"name": "Club master from a dense mix", "basis": "estimate", "start": {"lufs": -18, "tp": -5},
   "text": "One or two sentences on how to read or bend it.",
   "stages": [{"name": "Broad equaliser", "set": "-1 dB at 260 Hz, Q 0.7", "does": "what it is there for", "change": "up to 1 dB", "lufs": -18.2, "tp": -5.1}]}
 ],
 "steps": ["One act each, in order, with values, so that someone new can do it from this page alone."],
 "settings": [
  {"name": "Gain reduction", "sweet": "1 to 2 dB at the loudest hits", "range": "0.5 to 4 dB", "below": "nothing is heard", "above": "the groove flattens", "moves": "less when groups are already compressed", "basis": "several"}
 ],
 "tests": [{"title": "What each dB into the limiter gives", "text": "Our own test mix, 142 beats a minute, level matched.", "head": ["Past the ceiling", "Louder by"], "rows": [["2 dB", "1.6 dB"]]}],
 "right": ["How to tell that it is right: something to hear or to read off a meter."],
 "faults": [{"hear": "what is wrong", "cause": "", "fix": ""}],
 "variants": [{"name": "", "change": "another way to do it, with values, and when it wins"}],
 "notes": ["Anything else learned that fits no field above."],
 "sources": [{"name": "EBU Tech 3341, version 4 (2023): loudness meters", "url": "https://...", "read": "2026-12-31"}],
 "related": ["limiter"],
 "terms": ["glue", "2:1"]
}
```

- `chains` may be missing where an order of stages says nothing; every page under `styles` has at least one. 3 to 10 stages in order. `lufs` and `tp` are the loudness (integrated, over the full part) and the true peak in dBTP AFTER the stage; `start` gives both before the first one. The page draws them, so every stage has both.
- `basis`, for the sweet spot of a setting and for a chain: `several` = taught in more than one lesson we gathered; `once` = taught once; `published` = stated by a standard, a service, a plant, a maker or a mastering engineer in print, listed under `sources`; `measured` = measured by us on audio made for this guide; `estimate` = our own judgement. The furthest ends are our estimate unless a text says otherwise. Never raise a basis. A value worked out from others is `estimate`.
- `sweet` = what we expect to be acceptable without further thought. `range` = the furthest usable low and high. Units always: dB, dBTP, LUFS, LU, ms, Hz, Q or octaves, minutes, percent of what.
- `tests` hold only our own measurements, never someone else's.
- For any program. No product, artist, track, channel or video names. Exceptions: names of standards, of streaming services, shops and disc formats where the page is about them, and what stands in `sources`. Links outside the site stand only in `sources` (and go to a public page we read).
- Everything has one place: say it on the page where one would look and point there from the others.
- Slugs, sections and the list of pages stand in `_map.json`. `related` may only name slugs from there. A slug written in the text becomes a link.
- What belongs to single channels, groups and the balance of a mix stands in the sister guide on mixing.
