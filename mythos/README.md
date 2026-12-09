# OMNIS Mythos

A research library, laboratory and atlas for mythology, esoteric tradition,
consciousness, cosmic mysteries, ancient technology, natural pattern and the
connections between them.

This tree is **Mythos only**. It shares no files with `foundation/` (the OMNIS
Engineering qualification work) and cites none of it as support.

Start here:

- [`DISCOVERY_SWEEP_001.md`](DISCOVERY_SWEEP_001.md): what was recovered,
  what was found, what was built, what comes next.
- [`CHARTER.md`](CHARTER.md): the four lanes (evidence, interpretation,
  tradition, speculation) and the rules that keep them apart.
- [`findings/CYCLES_001.md`](findings/CYCLES_001.md): ancient calendar
  cycles sit on the mathematical frontier.

## Open the Observatory

Open `observatory/index.html` (the Atlas) or `observatory/lab.html` (the
Laboratory) in a browser. They need no server and no build tools: the data
is in `observatory/kb.js`.

## Work on the knowledge base

```sh
# edit mythos/kb/omnis_kb.json, then:
python3 mythos/tools/validate_kb.py          # charter rules
python3 mythos/tools/build_observatory.py    # regenerate observatory/kb.js
python3 -m unittest mythos/tools/test_mythos.py
```

The validator refuses, among other things: a node, claim or edge without a
lane; an evidence claim without a source; house mythology outside the
speculation lane; a "parallel" whose note claims descent; and a creative
"inspires" link presented as anything but speculation.

## Run the cycles engine

```sh
python3 mythos/tools/cycles.py             # table
python3 mythos/tools/cycles.py --markdown  # findings table
python3 mythos/tools/cycles.py --json      # everything
```

Python 3.9 or later, standard library only.
