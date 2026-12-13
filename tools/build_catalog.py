"""One-off: builds catalog/videos.json + videos.csv and copies the final MP4s into videos/.

Kept in the repo as a record of how the catalog was seeded (13 Dec 2026). From now on the
catalog is edited directly (or by the automation), not regenerated from this file.
"""
import csv, json, os, re, shutil, glob

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("PS_SRC", "/home/claude")   # where the original renders live (old workspace)

FP = "\n\nFollow for daily puzzles and brain teasers 🧠\n\n"
FC = "\n\nFollow for daily pause challenges and puzzles 🧠\n\n"
FI = "\n\nFollow for a new IQ puzzle every day 🧠\n\n"
FS = "\n\nFollow for daily puzzles and satisfying videos 🧠\n\n"
P_CELL = "Comment the cell 👇 I'll pin the first correct answer 📌"
P_PAUSE = "What was your score? Comment it 👇 Hit 0 ms = legend 🏆"
P_ABCD = "A, B, C or D? Comment your answer 👇 Only 2% get it right 🧠"
T_NEVER = "find the odd one, spot it, eye test, puzzle, brain teaser, visual puzzle, pause and solve"
T_EMOJI = "find the odd emoji, odd one out, emoji challenge, emoji puzzle, eye test, brain teaser, pause and solve"
T_IQ = "iq test, pattern puzzle, logic puzzle, brain teaser, puzzle, iq challenge, pause and solve"
T_WORD = "word search, find the word, word puzzle, brain teaser, puzzle, pause and solve"
T_MATCH = "matchstick puzzle, move one matchstick, math puzzle, iq test, brain teaser, pause and solve"
H_PZ = "#shorts #findit #puzzle #eyetest #brainteaser"
H_EMO = "#shorts #findtheoddoneout #emojichallenge #puzzle #brainteaser"
H_IQ = "#shorts #iqtest #puzzle #logicpuzzle #brainteaser"
D_EMO = "One emoji in this grid is different. Can you find it before the timer runs out? 👀\nComment the cell (like A1) 👇"


def tp(*extra):
    return "pause challenge, reflex test, 0 ms challenge, reaction time, " + ", ".join(extra) + ", pause and solve"


def hp(animal, last="#challenge"):
    return f"#shorts #pausechallenge #reflextest #{animal} {last}"


# name, series, format, generator, title, body, follow, hashtags, tags, pinned, answer, notes
V = [
 ("Puzzle 1 - bird", "Never moves", "never-moves", "gen/render.py (cfg/)", "One bird in this sketch NEVER moves 🐦 Can you find it? #shorts",
  "Every bird is flapping… except one. Spot the one that never moves and comment its cell 👇", FP, H_PZ, T_NEVER, P_CELL, "E10", ""),
 ("Puzzle 2 - fish", "Never moves", "never-moves", "gen/render.py (cfg/)", "One fish NEVER swims 🐟 Can you find it? #shorts",
  "All the fish are swimming… except one. Find it and comment the cell 👇", FP, H_PZ, T_NEVER, P_CELL, "J11", ""),
 ("Puzzle 3 - butterfly", "Never moves", "never-moves", "gen/render.py (cfg/)", "One butterfly NEVER flies 🦋 Can you spot it? #shorts",
  "Every butterfly is flapping… except one. Find it and comment the cell 👇", FP, H_PZ, T_NEVER, P_CELL, "C8", ""),
 ("Puzzle 4 - bee", "Never moves", "never-moves", "gen/render.py (cfg/)", "One bee NEVER buzzes 🐝 Can you spot it? #shorts",
  "All the bees are buzzing… except one. Find it and comment the cell 👇", FP, H_PZ, T_NEVER, P_CELL, "H10", ""),
 ("Puzzle 5 - ladybug", "Never moves", "never-moves", "gen/render.py (cfg/)", "One ladybug NEVER moves 🐞 Only sharp eyes find it #shorts",
  "Every ladybug is crawling… except one. Find it and comment the cell 👇", FP, H_PZ, T_NEVER, P_CELL, "B8", ""),
 ("Puzzle 6 - tangled lines", "Eye test", "eye-test", "p2/p_tangle.py", "Which line leads to the GIFT? 🎁 Only 3% get this right #shorts",
  "Follow the tangled lines with your eyes only. Is it A, B, C or D? Comment your answer 👇", FP, "#shorts #puzzle #eyetest #brainteaser #iqtest",
  "eye test, puzzle, brain teaser, visual puzzle, can you find it, pause and solve", "A, B, C or D? Comment your answer 👇 I'll pin the first correct one 📌", "", ""),
 ("Puzzle 7 - cup shuffle", "Eye test", "eye-test", "p2/p_cups.py", "Keep your eye on the ball 👀 Where is it? #shorts",
  "Watch the cups shuffle and track the ball. Cup 1, 2 or 3? It's harder than it looks 👇", FP, "#shorts #cupshuffle #eyetest #puzzle #challenge",
  "eye test, cup shuffle, puzzle, brain teaser, can you find it, pause and solve", "Cup 1, 2 or 3? Comment your answer 👇", "cup 3", ""),
 ("Puzzle 8 - odd emoji", "Odd emoji", "odd-emoji", "p2/p_emoji.py", "Only 1% can find the odd emoji in 10 seconds 😳 #shorts",
  D_EMO, FP, H_EMO, T_EMOJI, P_CELL, "G5", "Best performer: ~15K views (Instagram)"),
 ("Puzzle 9 - count the triangles", "IQ / logic", "iq-logic", "p2/p_triangles.py", "How many triangles do you see? Most people say 20 🔺 #shorts",
  "Count every triangle, including the hidden ones. Comment your number 👇", FP, "#shorts #iqpuzzle #triangles #brainteaser #puzzle",
  "count the triangles, iq test, brain teaser, puzzle, iq challenge, pause and solve", "How many did you count? Comment your number 👇", "", ""),
 ("Puzzle 10 - neon memory test", "Memory", "memory", "p2/p_memory.py", "Memory test: memorize this in 4 seconds 🧠 #shorts",
  "You get 4 seconds to memorize the grid. Then answer: A, B, C or D? Comment below 👇", FP, "#shorts #memorytest #brainteaser #puzzle #challenge",
  "memory test, brain test, puzzle, brain teaser, memory challenge, pause and solve", "A, B, C or D? Comment before you replay 👇", "", ""),
 ("Puzzle 11 - crack the code", "IQ / logic", "iq-logic", "p3/p_code.py", "Crack the 3-digit code 🔐 Only real detectives can #shorts",
  "Use the clues to find the 3-digit code. Comment it below 👇 No peeking at the comments first 👀", FP, "#shorts #crackthecode #logicpuzzle #brainteaser #puzzle",
  "crack the code, logic puzzle, riddle, brain teaser, puzzle, detective puzzle, pause and solve", "What's the code? Comment it 👇 I'll pin the first correct one 📌", "", ""),
 ("Puzzle 12 - which glass fills first", "IQ / logic", "iq-logic", "p3/p_glass.py (+ glass_sim.py)", "Which glass fills FIRST? 🥤 Most people get it wrong #shorts",
  "Follow the pipes carefully. Red valve = blocked pipe. Comment the glass number 👇", FP, "#shorts #whichglassfillsfirst #logicpuzzle #puzzle #brainteaser",
  "which glass fills first, logic puzzle, brain teaser, puzzle, iq test, pause and solve", "Which glass fills first? Comment the number 👇", "", ""),
 ("Puzzle 13 - IQ matrix", "IQ test", "iq-matrix", "p3/p_matrix.py (+ matrix_engine.py)", "IQ Test No. 13: Which tile completes it? Only 2% solve it 🧠 #shorts",
  "Find the pattern and pick A, B, C or D. Pause if you need more time ⏱️\nComment your answer 👇", FI, H_IQ, T_IQ, P_ABCD, "", "User likes IQ-matrix style"),
 ("Puzzle 14 - IQ rotation", "IQ test", "iq-matrix", "p3/p_matrix_more.py", "IQ Test No. 14: Which tile completes it? 🔄 #shorts",
  "Watch how the shapes rotate across each row, then pick A, B, C or D ⏱️\nComment your answer 👇", FI, H_IQ, T_IQ, P_ABCD, "", ""),
 ("Puzzle 15 - IQ overlay", "IQ test", "iq-matrix", "p3/p_matrix_more.py", "IQ Test No. 15: Which tile completes it? Only 2% get it 🧠 #shorts",
  "Combine the first two tiles in each row to find the third. A, B, C or D? ⏱️\nComment your answer 👇", FI, H_IQ, T_IQ, P_ABCD, "", ""),
 ("Puzzle 16 - IQ add the dots", "IQ test", "iq-matrix", "p3/p_matrix_more.py", "IQ Test No. 16: Count the dots and complete the pattern 🧠 #shorts",
  "Work out how the dots add up, then pick A, B, C or D ⏱️\nComment your answer 👇", FI, H_IQ, T_IQ, P_ABCD, "", ""),
 ("Pause 1 - mug smash v2", "Pause challenge", "pause-object", "p3/p_pause_v2.py", "Pause before the mug SMASHES! Can you hit 0 ms? ☕ #shorts",
  "The cat is pushing the mug off the table 😼 Pause the video at exactly 0 ms. Comment your best score 👇", FC, hp("cat"), tp("pause the video", "cat"), P_PAUSE, "", ""),
 ("Pause 2 - balloon pop", "Pause challenge", "pause-object", "p3/p_balloon.py", "Pause the moment the balloon POPS! 🎈 Can you hit 0 ms? #shorts",
  "Watch the gauge and pause on the exact frame it pops. Comment your best score 👇", FC, hp("balloon"), tp("pause the video", "balloon pop"), P_PAUSE, "", ""),
 ("Pause 3 - perfect pour", "Pause challenge", "pause-object", "p3/p_pour.py", "Stop the pour at EXACTLY full! 🧃 #shorts",
  "Pause the video the moment the juice reaches the rim. Not a drop more. Comment your score 👇", FC, hp("satisfying"), tp("pause the video", "satisfying"), P_PAUSE, "", ""),
 ("Hook 1 - find the word SMART", "Word search", "word-search", "p3/p_hook.py (+ hook_kit.py)", "Find the word SMART in 10 seconds 🔎 Only 3% can #shorts",
  "SMART is hidden somewhere in this grid. Comment where the S is (like C7) 👇", FP, "#shorts #wordsearch #findtheword #puzzle #brainteaser", T_WORD, "Where's the S? Comment the cell 👇", "", ""),
 ("Hook 2 - fruit math", "Math", "fruit-math", "p3/p_hook_math.py", "95% get this fruit math WRONG 🍎 #shorts",
  "Solve the last line. Look closely, every fruit counts 👀 Comment just the number 👇", FP, "#shorts #mathpuzzle #fruitmath #iqtest #brainteaser",
  "math puzzle, fruit math, iq test, brain teaser, puzzle, pause and solve", "Comment just the number 👇", "", "User felt this one is kid-level"),
 ("Hook 3 - spot 3 differences", "Eye test", "spot-difference", "p3/p_hook_diff.py", "Spot the 3 differences in 15 seconds 👀 Only 1% find all 3 #shorts",
  "How many differences did you find? Comment 1, 2 or 3 👇", FP, "#shorts #spotthedifference #eyetest #puzzle #emoji",
  "spot the difference, eye test, puzzle, brain teaser, visual puzzle, pause and solve", "How many did you find? 1, 2 or 3? 👇", "", ""),
 ("Hook 4 - who ate my momos", "IQ / logic", "logic-chat", "p3/p_hook_chat.py", "Who ate the momos? 🥟 Only ONE of them is telling the truth #shorts",
  "The hostel gang is arguing in the group chat. Only one person is telling the truth. Who ate the momos? Comment the name 👇", FP,
  "#shorts #logicpuzzle #riddle #detective #brainteaser", "logic puzzle, riddle, who did it, brain teaser, detective puzzle, pause and solve", "Who ate the momos? Comment the name 👇", "", ""),
 ("Hook 5 - move one matchstick", "Matchstick", "matchstick", "p3/p_hook_match.py (+ match_solver.py)", "Move ONE matchstick to fix 8+5=2 🔥 Only 2% can #shorts",
  "8+5=2 is wrong. Move just ONE matchstick to make it true 🔥 You have 15 seconds before the match burns out ⏱️\nComment the new equation 👇", FP,
  "#shorts #matchstickpuzzle #puzzle #iqtest #brainteaser", T_MATCH, "Comment the new equation 👇 I'll pin the first correct one 📌", "8-6=2", "Unique solution (verified by match_solver)"),
 ("Hook 6 - find the word GENIUS", "Word search", "word-search", "p3/p_hook_genius.py", "Find the word GENIUS 🔎 If you find it, you are one #shorts",
  "GENIUS is hidden somewhere in this grid. Comment where the G is (like C7) 👇", FP, "#shorts #wordsearch #genius #puzzle #brainteaser", T_WORD, "Where's the G? Comment the cell 👇", "", ""),
 ("Hook 7 - matchstick 5+3=7", "Matchstick", "matchstick", "p3/p_hook_match2.py (+ match_solver.py)", "Engineers only: move ONE matchstick to fix 5+3=7 🔥 #shorts",
  "5+3=7 is wrong. Move just ONE matchstick to make it true 🔥 Engineers say it's easy… prove it in 15 seconds ⏱️\nComment the new equation 👇\n\nTag an engineer friend who'd fail this 😏", FP,
  "#shorts #matchstickpuzzle #engineering #puzzle #brainteaser", "matchstick puzzle, move one matchstick, engineering, math puzzle, iq test, brain teaser, pause and solve",
  "Comment the new equation 👇 I'll pin the first correct one 📌", "5+2=7", "Unique solution (verified by match_solver)"),
 ("Hook 8 - IQ which shape is missing", "IQ test", "iq-matrix", "p3/p_hook_iq.py", "IQ Test No. 2: Which shape is missing? Only 2% get it right 🧠 #shorts",
  "Find the pattern and pick the missing shape: A, B, C or D? ⏱️ You have 15 seconds.\nComment your answer 👇 No cheating by reading the comments first 👀", FI,
  "#shorts #iqtest #puzzle #brainteaser #logicpuzzle", "iq test, which shape is missing, pattern puzzle, logic puzzle, brain teaser, pause and solve", P_ABCD, "C", ""),
 ("Hook 9 - pause before the phone cracks", "Pause challenge", "pause-object", "p3/p_pause_phone.py", "Pause before the phone CRACKS! 📱 99% can't hit 0 ms #shorts",
  "Pause the video at exactly 0 ms before the phone hits the floor. Comment your best score 👇", FC, hp("phone"), tp("pause the video", "phone"), P_PAUSE, "", ""),
 ("Pause 4 - cricket stumps (one chance)", "Pause challenge", "pause-object", "p3/p_cricket.py", "Pause when the ball hits the stumps 🏏 ONE chance #shorts",
  "ONE chance. 0 ms or nothing. Pause the exact moment the ball hits the stumps and comment your time 👇", FC, "#shorts #pausechallenge #cricket #reflextest #challenge",
  tp("pause the video", "cricket"), P_PAUSE, "", "Final version (one chance)"),
 ("Pause 5 - defuse the bomb (one chance)", "Pause challenge", "pause-object", "p3/p_bomb.py", "Defuse the bomb: pause at EXACTLY 0.00 💣 #shorts",
  "ONE chance. The screen goes dark… Pause the timer at exactly 0.00 to defuse it. Comment your time 👇", FC, "#shorts #pausechallenge #defusethebomb #reflextest #challenge",
  tp("pause the video", "defuse the bomb"), P_PAUSE, "", "Final version (one chance)"),
 ("Pause 6 - car crash (short)", "Pause challenge", "pause-object", "p3/p_car.py", "Pause before the car CRASHES! 🚗 Watch out for the fake brake #shorts",
  "It creeps… then boosts. Don't fall for the fake brake 😏 Pause at 0 ms before it crashes and comment your time 👇", FC, hp("car"), tp("pause the video", "car crash"), P_PAUSE, "", "Final version (short)"),
 ("Cat 1 - milk glass", "Cat pause", "knock-off", "p3/make_cat.py milk", "Pause before the glass SHATTERS! 🥛 Can you hit 0 ms? #shorts",
  "The cat is pushing the milk off the table 😼 Pause at exactly 0 ms. Comment your score 👇", FC, "#shorts #pausechallenge #cat #reflextest #catlovers", tp("pause the video", "cat"), P_PAUSE, "", ""),
 ("Cat 2 - plant pot", "Cat pause", "knock-off", "p3/make_cat.py plant", "Pause before the pot BREAKS! 🪴 Can you hit 0 ms? #shorts",
  "The cat is pushing the plant off the shelf 😼 Pause at exactly 0 ms. Comment your score 👇", FC, "#shorts #pausechallenge #cat #reflextest #catlovers", tp("pause the video", "cat"), P_PAUSE, "", ""),
 ("Cat 3 - egg HARD MODE", "Cat pause", "knock-off", "p3/p_cat_egg.py", "Pause before the cat drops the egg 🥚 HARD MODE #shorts",
  "Pause the video at exactly 0 ms before the egg falls 😼🥚\nIt's faster than you think. Comment your time 👇", FC, hp("cat"), tp("pause the video", "cat", "egg"), P_PAUSE, "",
  "Top pause reel: ~2.6K views. Base template for every knock-off reel"),
 ("Cat 4 - flower vase", "Cat pause", "knock-off", "p3/make_cat.py vase", "Pause before the vase SMASHES! 🏺 Can you hit 0 ms? #shorts",
  "The cat is pushing the vase off the table 😼 Pause at exactly 0 ms. Comment your score 👇", FC, "#shorts #pausechallenge #cat #reflextest #catlovers", tp("pause the video", "cat"), P_PAUSE, "", ""),
 ("Cat 5 - birthday cake", "Cat pause", "knock-off", "p3/make_cat.py cake", "Pause before the cake SPLATS! 🎂 Can you hit 0 ms? #shorts",
  "The cat is pushing the birthday cake off the table 😼 Pause at exactly 0 ms. Comment your score 👇", FC, "#shorts #pausechallenge #cat #reflextest #catlovers", tp("pause the video", "cat"), P_PAUSE, "", ""),
 ("Cat 5 - birthday cake HARD MODE", "Cat pause", "knock-off", "p3/make_cat.py cake (HARD)", "Pause before the cake SPLATS! 🎂 HARD MODE #shorts",
  "2x speed 😼🎂 Pause at exactly 0 ms before the cake hits the floor. Comment your score 👇", FC, "#shorts #pausechallenge #cat #reflextest #challenge", tp("pause the video", "cat"), P_PAUSE, "", ""),
 ("Cat 6 - laptop IMPOSSIBLE MODE", "Cat pause", "knock-off", "p3/make_cat.py laptop", "Pause before the laptop BREAKS! 💻 IMPOSSIBLE MODE #shorts",
  "3x speed 😼💻 Almost nobody hits 0 ms on this one. Can you? Comment your score 👇", FC, "#shorts #pausechallenge #cat #reflextest #challenge", tp("pause the video", "cat"), P_PAUSE, "", ""),
 ("Odd Emoji 2 - kissing face HARD", "Odd emoji", "odd-emoji", "p2/p_emoji_face_hard.py", "Find the odd emoji 😗 HARD MODE #shorts",
  "One emoji is different from the rest, and the tilted faces make it tricky 👀 Comment the cell (like A1) 👇", FP, H_EMO, T_EMOJI, P_CELL, "", "~2K views: too noisy/hard vs the 15K one"),
 ("Odd Emoji 3 - clock HARD", "Odd emoji", "odd-emoji", "p2/p_emoji_clock_hard.py", "Find the ODD clock ⏰ HARD MODE #shorts",
  "One clock shows a different time. Find it before the timer runs out and comment the cell (like A1) 👇", FP, "#shorts #findtheoddoneout #eyetest #puzzle #brainteaser",
  "find the odd one, odd one out, eye test, clock puzzle, brain teaser, pause and solve", P_CELL, "", "~2K views: too small/hard vs the 15K one"),
 ("Odd Emoji 4 - smirking cat", "Odd emoji", "odd-emoji", "p2/p_emoji4.py", "Only sharp eyes can find the odd cat in 10 seconds 😼 #shorts",
  "One cat in this grid is different. Can you find it before the timer runs out? 👀\nComment the cell (like A1) 👇", FP, "#shorts #findtheoddoneout #emojichallenge #catlovers #puzzle",
  "find the odd emoji, odd one out, emoji challenge, cat emoji, eye test, brain teaser, pause and solve", P_CELL, "E7", "Exact 15K format"),
 ("Slime Tetris - will the last block fit", "Satisfying", "satisfying", "tetris/ (plan.py, build.py, jelly.c, render.py)", "Will the last block FIT? 😳 Slime Tetris #shorts",
  "Satisfying slime Tetris 🫠 Comment YES or NO before the last block lands, then watch till the end 👇", FS, "#shorts #satisfying #oddlysatisfying #tetris #slime",
  "satisfying, oddly satisfying, tetris, slime, satisfying video, pause and solve", "Did it fit? YES or NO 👇", "", ""),
 ("Odd Emoji 5 - happy face", "Odd emoji", "odd-emoji", "p2/p_emoji5.py", "Only 1% can find the odd emoji in 10 seconds 😳 #shorts", D_EMO, FP, H_EMO, T_EMOJI, P_CELL, "D3", "15K format, medium difficulty"),
 ("Odd Emoji 6 - confused face", "Odd emoji", "odd-emoji", "p2/p_emoji6.py", "Can you find the odd emoji? 😕 Only 1% can #shorts", D_EMO, FP, H_EMO, T_EMOJI, P_CELL, "F4", "15K format, hard"),
 ("Odd Emoji 7 - worried face", "Odd emoji", "odd-emoji", "p2/p_emoji7.py", "Find the odd emoji in 10 seconds 😧 #shorts", D_EMO, FP, H_EMO, T_EMOJI, P_CELL, "F7", "15K format, easier"),
 ("Cat 7 - BIG egg HARD MODE", "Cat pause", "knock-off", "p3/make_egg2.py big", "Pause before the egg CRACKS! 🥚 HARD MODE #shorts",
  "Pause at exactly 0 ms before the egg hits the floor 😼🥚 It's faster than you think. Comment your score 👇", FC, hp("cat"), tp("pause the video", "cat", "egg"), P_PAUSE, "", "Bigger egg version of Cat 3"),
 ("Cat 8 - GOLDEN egg HARD MODE", "Cat pause", "knock-off", "p3/make_egg2.py gold", "Pause before the GOLDEN egg cracks! 🥇🥚 #shorts",
  "Save the golden egg 😼 Pause at exactly 0 ms before it hits the floor. Comment your score 👇", FC, hp("cat"), tp("pause the video", "cat", "golden egg"), P_PAUSE, "", ""),
 ("Cat 9 - GIANT egg IMPOSSIBLE MODE", "Cat pause", "knock-off", "p3/make_egg2.py giant", "Pause before the GIANT egg cracks! 🥚 IMPOSSIBLE MODE #shorts",
  "3x speed 😼 Almost nobody hits 0 ms on this one. Can you? Comment your score 👇", FC, hp("cat"), tp("impossible challenge", "cat", "egg"), P_PAUSE, "", ""),
 ("Cat 10 - DINO egg HARD MODE", "Cat pause", "knock-off", "p3/make_egg2.py dino", "Pause before the DINO egg cracks! 🦖🥚 #shorts",
  "The cat is about to knock the dino egg off 😼 Pause at exactly 0 ms. Comment your score 👇", FC, hp("cat"), tp("pause the video", "cat", "dino egg"), P_PAUSE, "", ""),
 ("Cat 11 - RAINBOW egg HARD MODE", "Cat pause", "knock-off", "p3/make_egg2.py rainbow", "Pause before the RAINBOW egg cracks! 🌈🥚 #shorts",
  "Save the rainbow egg 😼 Pause at exactly 0 ms before it hits the floor. Comment your score 👇", FC, hp("cat"), tp("pause the video", "cat", "rainbow egg"), P_PAUSE, "", ""),
 ("Cat 12 - grey cat BIG egg HARD MODE", "Cat pause", "knock-off", "p3/make_egg2.py grey", "Pause before the egg CRACKS! 🥚 Grey cat edition #shorts",
  "This cat is FAST 😼 Pause at exactly 0 ms before the egg hits the floor. Comment your score 👇", FC, hp("catlovers"), tp("pause the video", "grey cat", "egg"), P_PAUSE, "", "Tests grey cat vs orange cat"),
 ("Pause 7 - hamster cupcake HARD MODE", "Pause challenge", "knock-off", "p3/p_critter_hamster.py (v1 stiff arm)", "Pause before the cupcake SPLATS! 🧁 HARD MODE #shorts",
  "This hamster has no chill 🐹 Pause at exactly 0 ms before the cupcake hits the floor. Comment your score 👇", FC, hp("hamster"), tp("pause the video", "hamster", "cupcake"), P_PAUSE, "", "Older stiff arm"),
 ("Pause 8 - puppy watermelon HARD MODE", "Pause challenge", "knock-off", "p3/p_critter_puppy.py (v1 stiff arm)", "Pause before the watermelon SMASHES! 🍉 HARD MODE #shorts",
  "Bad puppy 🐶 Pause at exactly 0 ms before the watermelon hits the floor. Comment your score 👇", FC, hp("puppy"), tp("pause the video", "puppy", "watermelon"), P_PAUSE, "", "Older stiff arm"),
 ("Pause 9 - panda boba HARD MODE", "Pause challenge", "knock-off", "p3/p_critter_panda.py (v1 stiff arm)", "Pause before the boba SPILLS! 🧋 HARD MODE #shorts",
  "Not the boba 😭🐼 Pause at exactly 0 ms before it hits the floor. Comment your score 👇", FC, hp("panda", "#bobatea"), tp("pause the video", "panda", "boba tea"), P_PAUSE, "", "Older stiff arm"),
 ("Pause 10 - cat GOLDEN egg HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py catgold", "Save the GOLDEN egg! 🥇 Pause at exactly 0 ms #shorts",
  "Pause at exactly 0 ms before the golden egg hits the floor 😼 Comment your score 👇", FC, hp("cat"), tp("pause the video", "cat", "golden egg"), P_PAUSE, "", "New arm"),
 ("Pause 11 - bunny donut HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py bunny", "Pause before the donut DROPS! 🐰🍩 #shorts",
  "This bunny wants the donut on the floor 🐰 Pause at exactly 0 ms before it lands. Comment your score 👇", FC, hp("bunny"), tp("pause the video", "bunny", "donut"), P_PAUSE, "", "New arm"),
 ("Pause 12 - hamster boba HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py hamsterboba", "Not the boba 😭🐹 Pause before it SPILLS! #shorts",
  "This hamster has no chill 🐹 Pause at exactly 0 ms before the boba hits the floor. Comment your score 👇", FC, hp("hamster", "#bobatea"), tp("pause the video", "hamster", "boba tea"), P_PAUSE, "", "New arm"),
 ("Pause 13 - puppy cupcake IMPOSSIBLE MODE", "Pause challenge", "knock-off", "p3/make_critter.py puppycake", "Pause before the cupcake SPLATS! 🧁 IMPOSSIBLE MODE #shorts",
  "3x speed 🐶 Almost nobody hits 0 ms on this one. Can you? Comment your score 👇", FC, hp("puppy"), tp("impossible challenge", "puppy", "cupcake"), P_PAUSE, "", "New arm"),
 ("Pause 14 - panda watermelon HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py pandamelon", "Pause before the watermelon SMASHES! 🍉🐼 #shorts",
  "This panda is up to no good 🐼 Pause at exactly 0 ms before the watermelon hits the floor. Comment your score 👇", FC, hp("panda"), tp("pause the video", "panda", "watermelon"), P_PAUSE, "", "New arm"),
 ("Pause 15 - cat tomato HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py cattomato", "Save the tomato 🍅 Pause before it SPLATS! #shorts",
  "Save the tomato 🍅 Pause at exactly 0 ms before it hits the floor. Comment your score 👇", FC, hp("catlovers"), tp("pause the video", "cat", "tomato"), P_PAUSE, "", ""),
 ("Pause 16 - panda pumpkin HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py pandapumpkin", "Pause before the pumpkin SMASHES! 🎃🐼 #shorts",
  "Can you hit 0 ms before the pumpkin hits the floor? 🎃 Comment your score 👇", FC, hp("panda"), tp("pause the video", "panda", "pumpkin"), P_PAUSE, "", ""),
 ("Pause 17 - puppy coconut HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py puppycoconut", "Pause before the coconut CRACKS! 🥥🐶 #shorts",
  "Can you hit 0 ms before the coconut hits the floor? 🥥 Comment your score 👇", FC, hp("puppy"), tp("pause the video", "puppy", "coconut"), P_PAUSE, "", ""),
 ("Pause 18 - hamster mango IMPOSSIBLE MODE", "Pause challenge", "knock-off", "p3/make_critter.py hamstermango", "Not the mango 😭🥭 IMPOSSIBLE MODE #shorts",
  "3x speed 🐹 Pause at exactly 0 ms before the mango splats. Comment your score 👇", FC, hp("hamster"), tp("impossible challenge", "hamster", "mango"), P_PAUSE, "", "Good one for an Indian audience"),
 ("Pause 19 - plush cat BIG egg HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py plushegg", "This soft cat has no mercy 🧸🥚 Pause at 0 ms #shorts",
  "Pause at exactly 0 ms before the egg hits the floor 😼 Comment your score 👇", FC, hp("catlovers"), tp("pause the video", "plush cat", "egg"), P_PAUSE, "", "Plush style. Compare with Cat 3"),
 ("Pause 20 - plush cat tomato HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py plushtomato", "Soft cat, hard mode 🧸🍅 Pause before the tomato SPLATS! #shorts",
  "Pause at exactly 0 ms before the tomato hits the floor 😼 Comment your score 👇", FC, hp("catlovers"), tp("pause the video", "plush cat", "tomato"), P_PAUSE, "", "Plush style"),
 ("Pause 21 - plush cat mango HARD MODE", "Pause challenge", "knock-off", "p3/make_critter.py plushmango", "Not the mango 😭🧸 Pause before it SPLATS! #shorts",
  "Pause at exactly 0 ms before the mango hits the floor 😼 Comment your score 👇", FC, hp("catlovers"), tp("pause the video", "plush cat", "mango"), P_PAUSE, "", "Plush style"),
 ("Pause 22 - plush cat egg SKY", "Pause challenge", "knock-off", "p3/make_critter.py bg_sky", "Pause before the egg CRACKS! ☁️🥚 #shorts",
  "Pause at exactly 0 ms before the egg hits the floor 😼 Comment your score 👇", FC, hp("catlovers"), tp("pause the video", "plush cat", "egg"), P_PAUSE, "", "Sky background. Test this first"),
 ("Pause 23 - plush cat tomato KITCHEN", "Pause challenge", "knock-off", "p3/make_critter.py bg_kitchen", "Pause before the tomato SPLATS! 🍅 Kitchen chaos #shorts",
  "Pause at exactly 0 ms before the tomato hits the floor 😼 Comment your score 👇", FC, hp("catlovers"), tp("pause the video", "plush cat", "tomato"), P_PAUSE, "", "Kitchen background"),
 ("Pause 24 - puppy watermelon GARDEN", "Pause challenge", "knock-off", "p3/make_critter.py bg_garden", "Picnic ruined? 🍉🐶 Pause before it SMASHES! #shorts",
  "Bad puppy 🐶 Pause at exactly 0 ms before the watermelon hits the grass. Comment your score 👇", FC, hp("puppy"), tp("pause the video", "puppy", "watermelon"), P_PAUSE, "", "Garden background"),
 ("Pause 25 - panda boba NEON", "Pause challenge", "knock-off", "p3/make_critter.py bg_neon", "Pause before the boba SPILLS! 🧋 Neon edition #shorts",
  "Not the boba 😭🐼 Pause at exactly 0 ms before it hits the floor. Comment your score 👇", FC, hp("panda", "#bobatea"), tp("pause the video", "panda", "boba tea"), P_PAUSE, "", "Neon background"),
 ("Pause 26 - bunny donut BEDROOM", "Pause challenge", "knock-off", "p3/make_critter.py bg_bedroom", "Pause before the donut DROPS! 🍩🐰 #shorts",
  "This bunny wants the donut on the floor 🐰 Pause at exactly 0 ms before it lands. Comment your score 👇", FC, hp("bunny"), tp("pause the video", "bunny", "donut"), P_PAUSE, "", "Bedroom background"),
]

KNOWN = {"Puzzle 8 - odd emoji": {"instagram": {"views": 15000}},
         "Cat 3 - egg HARD MODE": {"instagram": {"views": 2600}},
         "Odd Emoji 2 - kissing face HARD": {"instagram": {"views": 2000}},
         "Odd Emoji 3 - clock HARD": {"instagram": {"views": 2000}}}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def find_src(name):
    hits = [p for p in glob.glob(f"{SRC}/**/{glob.escape(name)}.mp4", recursive=True) if "pause-and-solve" not in p]
    return hits[0] if hits else None


def main():
    os.makedirs(f"{REPO}/videos", exist_ok=True); os.makedirs(f"{REPO}/catalog", exist_ok=True)
    out, missing = [], []
    for i, (name, series, fmt, gen, title, body, follow, tags_h, tags, pinned, ans, notes) in enumerate(V, 1):
        vid = slug(name)
        desc = body + follow + tags_h
        src = find_src(name)
        if src:
            shutil.copy(src, f"{REPO}/videos/{vid}.mp4")
        else:
            missing.append(name)
        posted = KNOWN.get(name, {})
        out.append({
            "id": vid, "n": i, "name": name, "series": series, "format": fmt, "generator": gen,
            "file": f"videos/{vid}.mp4",
            "youtube": {"title": title, "description": desc, "tags": [t.strip() for t in tags.split(",")],
                        "pinned_comment": pinned, "made_for_kids": False, "category": "Entertainment"},
            "instagram": {"caption": desc.replace("#shorts", "#pauseandsolve")},
            "answer": ans or None, "notes": notes or None,
            "status": {"instagram": "posted" if "instagram" in posted else "unknown", "youtube": "unknown"},
            "known_metrics": posted or None,
        })
    json.dump(out, open(f"{REPO}/catalog/videos.json", "w"), ensure_ascii=False, indent=1)
    with open(f"{REPO}/catalog/videos.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["n", "id", "name", "series", "format", "generator", "file", "youtube_title", "youtube_description", "youtube_tags",
                    "pinned_comment", "instagram_caption", "answer", "notes", "status_instagram", "status_youtube"])
        for r in out:
            w.writerow([r["n"], r["id"], r["name"], r["series"], r["format"], r["generator"], r["file"], r["youtube"]["title"],
                        r["youtube"]["description"], ", ".join(r["youtube"]["tags"]), r["youtube"]["pinned_comment"],
                        r["instagram"]["caption"], r["answer"] or "", r["notes"] or "", r["status"]["instagram"], r["status"]["youtube"]])
    print(len(out), "videos; missing:", missing)


if __name__ == "__main__":
    main()
