# Editing rules

## Hard rules (owner)
1. A shot lasts **at most 4.9 s**.
2. Two shots from one source are never consecutive pieces. `cutshots.py` leaves at least 6 s unused between them.
3. Neighbouring shots come from different sources.
4. No near-identical pictures. `cutshots.py` drops CLIP similarity of 0.93 or more; the sheet is still checked by eye.
5. No filler. If a line lacks footage, report the gap.
6. **Short clips are not a licence.** Every source passes the rights gate, whatever the shot length.

## Rhythm (from 18 measured videos)
- Hook: 1.5-3 s shots (Street Gems roof film opens with five shots of about 1-3 s). Body: 3-4.9 s.
- The best-looking references sit at a 3-4.5 s median. Shots of 8 s and more belong to relaxation films.
- 3-5 minutes needs about 45-75 shots at this pace. The brief says 36-60; pick from the story, not the count.
- Never three shots in a row with the same camera movement.
- Plain cuts. One dissolve only for a jump in time.
- Maps: at most 2, each under 6 s, and only for position, terrain or route.
