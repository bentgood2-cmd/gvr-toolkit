# Argot: a programming language learned from a model’s thoughts

Brett Goodwin, Archon Systems Division · December 2026

## Abstract

Some language models now reason in vectors instead of words. This paper presents Argot, a system that learns a small programming language from those vectors by watching what they cause. In its basic form it is given no correct answers and is not told what the subject is. The last six rounds, on models with a blurred picture of their world or none at all, needed a small amount of true data.

On two released models, the learned language solved more problems than the model it came from: 99.4% against 93.9% on CODI, and 89.2% against 58.1% on Coconut. Programs 32 steps long, compiled to their shortest form, ran correctly 98.3% and 94.2% of the time, although the models can follow only about three steps unaided.

The language also works as a debugger. It showed that CODI read “5 people get on the bus” as subtracting 5. A direct edit to one weight matrix, with no training, raised accuracy on such problems from 20.3% to 91.0%. An automatic version of this loop fixed about half of the misreadings it found, without measurable harm to general maths. Eight compiled programs were also installed in CODI as made-up words, and ran correctly 96.9% of the time on average, at a cost of 1.6 points of general maths.

The method is not limited to numbers. In small agents whose only memory is a vector they invented themselves, Argot found the states, the separate parts of each state, and the conditional rules. It translated thoughts between two unrelated agents without error, where raw thoughts were useless. In worlds of 48,000 states it learned the rules from 3,000 thoughts, found a hidden switch that no question mentioned, and turned goals into programs that worked in 598 of 600 cases. In Othello-GPT, a released model that was never shown a board, it found the colours of 35 of the 36 inner squares, flipped discs in the model’s thoughts with exactly the right effect 95.1% of the time, and learned how captures work. The same method found no colours in a sister model trained on human games, which does not hold its board as cleanly. With the first model’s language on loan, and a confidence on every part, Argot read 90.7% of that model’s discs correctly and removed 30.6% of its illegal favourite moves. Left to teach itself from that model, Argot learned the model’s own mistaken rules, so a language learned from a model describes what it believes, not what is true. Compared with true boards, that language became a readable bug report: the model often flips discs without checking that the line is closed, and forgets the far end of long lines. In an ordinary language model, Qwen2.5-1.5B, there was no running state to read. Argot kept the state for it instead, and raised correct answers on five-sentence stories from 56% to 99%. A second model gained much less. When the model itself translated ordinary sentences into Argot, 72% of people were placed correctly after five sentences, against 42% for the model alone. On a further set of stories, checking each translation by renaming the people and rooms raised this from 76% to 83%, but could not catch what the model misunderstood consistently. Asking a simulated person about 14 of 38 doubtful wordings, once each, raised a harder set from 68% to 94%. The scope is still narrow: short arithmetic problems on two released models built from GPT-2, two small models of one board game, small made-up text worlds, and short stories in two ordinary language models. Of 146 predictions locked in advance across the completed tests of rounds 2 to 18, 122 held.

## 1. Introduction

Some language models no longer reason in words. They think in *latent thoughts*: vectors passed from one step to the next, never turned into text. People call this private code *neuralese*. It is compact, but nobody can read it directly.

This paper asks a practical question. Can we learn a programming language from neuralese: one that lets us read what the model is doing as a program, and write programs the model will run?

Argot is a working answer on small models. It watches which thoughts have the same consequences, learns what each instruction does to them, and builds a language from the result. It is never told that the task is arithmetic.

The work makes four contributions:

1. **A language defined by consequences.** Two thoughts mean the same thing if the model then behaves the same way. Grouping thoughts by how similar they look failed; grouping them by what they cause worked.
2. **Self-repair.** A learned instruction table contains errors. Argot corrects them by checking instructions against each other, using no outside knowledge.
3. **A compiler that runs on the model.** Long programs become the shortest equivalent instructions the model can execute.
4. **A debugger.** The language shows when a model has misunderstood a sentence. That misunderstanding can then be fixed directly in the weights, without training.

What is not new: earlier work had already shown that these models store intermediate values in particular thoughts (Section 2). Argot builds on that.

## 2. Background and terms

### The models

Both released models are versions of GPT-2 small, trained to solve grade-school maths problems by producing six latent thoughts and then a short answer.

- **Coconut** feeds its last hidden state back in as the next input ([Hao et al., 2024](https://arxiv.org/abs/2412.06769)). It is trained by gradually replacing written reasoning steps with thoughts. The checkpoint used here is `ModalityDance/latent-tts-coconut`.
- **CODI** learns its thoughts by copying a version of itself that reasons in words ([Shen et al., 2025](https://arxiv.org/html/2502.21074v3)). The checkpoint used here is `zen-E/CODI-gpt2`.

Earlier rounds also used small models trained from scratch on arithmetic with 23 possible values.

### Earlier work

- [Cywiński and colleagues (2025)](https://www.lesswrong.com/posts/YGAimivLxycZcqRFR/can-we-interpret-latent-reasoning-using-current-mechanistic) studied a Llama-based CODI model. They found the two intermediate values of three-step problems in its third and fifth thoughts, and showed that changing those thoughts changes the answer.
- [Dilgren and Wiegreffe (2026)](https://arxiv.org/pdf/2604.04902v1) decoded reasoning traces from Coconut and CODI, and concluded that such models are moderately interpretable.
- [LILO](https://arxiv.org/html/2310.19791v2) builds libraries of reusable functions by compressing programs. Argot uses the same idea to choose its primitives, but on instructions learned from a network rather than on written code.
- [ROME](https://arxiv.org/abs/2202.05262) edits a fact in a language model by changing one matrix. Argot’s repairs use the same kind of closed-form edit.
- The post [Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/) proposes treating a network’s weights as a program that can be edited directly. It prompted Section 6.
- [Weight space misfolding](https://arxiv.org/html/2612.17230v1) studies harmful weight edits and documents their side effects. It is why every repair here is checked for damage.

### Terms

| Term | Meaning in this paper |
| --- | --- |
| Thought | One of the six vectors a model produces before answering |
| Register | A thought that holds a running result the model goes on to use |
| State | A class of thoughts that all lead to the same behaviour; in practice, one number |
| Instruction | A sentence that changes the state, such as “He buys 5 more marbles” |
| Table | For every state and instruction, the state that follows |
| Primitive | One of a few instructions from which the others can be built |
| Slip | A wrong answer on a problem whose rule the model otherwise follows |
| Pre-registered | Predictions written down and locked before the test was run |

## 3. How Argot learns a language

Argot sees only the input text, the model’s thoughts, and the model’s own answers. It never sees a correct answer. The true rules of arithmetic are used only afterwards, for scoring.

1. **Find the registers.** Change one sentence of a problem at a time and see which thoughts change. A register for step one changes when sentence one changes, but not when sentence two does. It must also matter: swapping it with a register from another problem must change the answer.
2. **Find the states.** Take about a thousand real thoughts. Write each one into the same twelve test problems and record the answers. Thoughts that produce the same answers are the same state. The number of states is discovered, not supplied.
3. **Learn the table.** Write a state into the register, let the model process one instruction, and read the next register. Repeat for every state and instruction.
4. **Repair the table.** Suppose “buy 9, then give away 4” has behaved like “buy 5” wherever both are known. That route then gets a vote on every unknown or doubtful entry for “buy 5”. Votes are weighted by how reliable each route has been. The original measurement always keeps its own vote, so repairs cannot drift away from the data.
5. **Invent primitives.** Choose the small set of instructions that gives the shortest total description of the whole table.
6. **Compile.** A program is a function from states to states. Two programs are equal if their functions agree. The compiler folds a program step by step into the shortest equivalent sentences.
7. **Learn new sentences.** Show the model an unfamiliar sentence a few times and see what it does to the thought. The known instruction that explains the change is the sentence’s meaning *to the model*.

### When Argot refuses

Argot stops, rather than producing a language, if it finds no registers, if states cannot be recognised when they reappear, or if instructions mostly lead to unknown states. In the arithmetic rounds it refused every control it was given: thoughts shuffled between problems, an untrained network, and GPT-2 before latent training. Section 19 describes a faulty control in round 9.

## 4. How it was tested

Every headline result comes from a test whose predictions, code and data were locked before it ran. Each locked test was scored once. When a prediction failed, it stayed failed. Fixes were tested on new models, new random seeds or new wordings.

| Round | Model | Question |
| --- | --- | --- |
| 1 | Six small arithmetic models | Does the first version work? (No) |
| 2 | Two newly trained small models, one with a secret operator | Does defining states by consequence fix it? |
| 3 | CODI | Does it work on a released model with open-ended numbers? |
| 4 and 4b | CODI and Coconut | Does one version work on two differently trained models? |
| 5 | CODI | Can a misunderstanding found by Argot be fixed in the weights? |
| 6 | CODI and Coconut | Can finding and fixing be automatic? |
| 7 | CODI | Can whole programs be installed as new words? |
| 8 | CODI and Coconut | Can models hand each other thoughts? How robust is a thought? |
| 9 | Four small agents in text worlds | Does it work when thoughts are not numbers? |
| 10 | Three small agents in 48,000-state worlds | Does it work when states cannot be listed and one part is hidden? |
| 11 | Othello-GPT, on new games | Does it work on a released model that was not built for it? |
| 11b | A sister Othello model, on its own games | Did it fail there only because the games were unfamiliar? |
| 12 | The sister Othello model, on new games of its own | Can a borrowed language with confidences read a blurred model? |
| 13 | The sister Othello model, without the clean one | Can its language clean itself up, and what does it learn if not? |
| 14 | The sister Othello model’s own rules | Which rules does it have wrong, and what is each worth? |
| 15 | Qwen2.5-1.5B, an ordinary language model | Is there a state to read, and can Argot supply one if not? |
| 16 | Qwen2.5-1.5B, reading ordinary sentences | Can the model translate free text into Argot, and does that beat its own notes? |
| 17 | Qwen2.5-1.5B, with every reading checked | Does a generate, verify and repair loop catch misreadings? |
| 18 | Qwen2.5-1.5B, with a simulated person to ask | When should Argot ask, and how few questions are enough? |

The problems on the released models use starting numbers from 1 to 60 and up to three sentences, such as: “Sam has 12 marbles. He finds 9 more marbles. He gives away 4 marbles. How many marbles does Sam have now?” Damage to general ability is measured on all 1,319 test problems of GSM8K, a public set of grade-school maths questions.

## 5. Results: reading and writing

### The language rediscovers arithmetic

On CODI in round 3, Argot found 74 states. Each one stood for a different number, though it was never told that the thoughts were numbers. It compressed 41 instructions into two primitives, “add 3” and “subtract 4”, which spell all 38 additions and subtractions. Adding 5, for example, is three 3s and one minus 4.

On a small model trained with a secret, made-up operator, Argot recovered that operator exactly. It became a primitive with no human name.

### The language is more accurate than the model

In round 4, the extracted language answered problems without using the network at all, on 900 new problems per model.

|  | CODI | Coconut |
| --- | --- | --- |
| Model’s own accuracy | 93.9% | 58.1% |
| Language’s accuracy | 99.4% | 89.2% |
| Language with a scrambled table | 0.7% | 0.8% |
| Times it repeated the model’s wrong answer | 0 of 55 | 9 of 377 |

The language does better because it keeps the rule and drops the slips. The model follows the right rule most of the time and trips occasionally. Learning from many thoughts averages the trips away. Self-repair matters a great deal here: before it, the language scored 81.8% on CODI and 51.8% on Coconut.

### Long programs run on the model

Both models can handle only about three steps at a time. Argot compiles a long program into the shortest equivalent sentences, runs those on the model, and reads the answer. The baseline feeds the original program in small chunks and pastes each answer into the next problem. The best chunk size is reported.

| 32-step programs | CODI | Coconut |
| --- | --- | --- |
| Compiled by Argot | 98.3% | 94.2% |
| Best chunked baseline | 88.3% | 71.7% |
| Whole program in one prompt | 0.8% | 1.7% |
| Word problems used by Argot, on average | 1.9 | 2.4 |

The gain comes from finding a shorter program, not from making the model better at long ones.

### New instructions are learned quickly

Shown a single use of an instruction outside its training range, such as “add 27”, CODI’s language predicted every other case correctly (590 of 590). Coconut’s needed more: 62.5% after one example and 91.6% after five.

### New wordings are harder

On sentences it had never seen, the language was less accurate than the models: 38.0% against 43.7% on CODI, and 22.4% against 32.4% on Coconut. It leaves some sentences unknown, and when a model misreads a sentence, the language copies the misreading. That second weakness is what makes it a good debugger.

## 6. Finding a misunderstanding and fixing it

### The bug

Argot learned what each sentence means *to the model*, not to a person. For CODI, “At a stop 5 people get on” meant *subtract* 5. The same was true of “board”, “enter”, “climb on” and “hop on”. Yet it understood “join”, and “5 more people get on”.

Swapping internal activity between sentences showed where the mistake sits. In the first layers the wrong meaning is on the verb. By about the seventh of the twelve layers it has moved to the full stop at the end of the sentence.

### The fix

The repair changes one weight matrix so that “get on”, “board” and “enter” produce the internal pattern of “join”. It is calculated directly, with no training.

| Round 5, CODI | Before | After |
| --- | --- | --- |
| Bus problems answered correctly | 20.3% (61 of 300) | 91.0% (273 of 300) |
| New phrasings of the three verbs read as adding | 26% | 94.5% |
| Verbs not included in the fix | 21% | 59% |
| GSM8K problems right | 537 of 1,319 | 534 of 1,319 |

A random change of the same size to the same matrix fixed nothing. The repair spread to “hop on” but not to “climb on”.

### Making it automatic

Round 6 turned this into a loop of generate, verify and repair:

1. **Generate.** Find a misread sentence and calculate a fix from a sentence the model understands.
2. **Verify.** Check that the sentence is fixed, that no understood sentence is lost, and that general maths is unharmed.
3. **Repair.** If a check fails, try another layer, another source sentence or another strength. If nothing passes, leave the model alone.

A person still supplies one thing: whether each verb should add or subtract. The loop ran on 51 sentences in four scenes neither model had been tested on: a room, a parking lot, a bookshelf and a coin jar.

| Round 6 | CODI | Coconut |
| --- | --- | --- |
| Misread sentences found | 18 of 51 | 8 of 51 |
| Fixed | 8 | 4 |
| Left alone, because no fix passed | 10 | 4 |
| Attempts that fixed the sentence but were rejected for damage | 10 | 6 |
| Fixed sentences, right in new wordings, before and after | 46.2% to 69.4% | 28.8% to 73.8% |
| Sentences already understood, before and after | 69.9% to 70.5% | 66.7% to 67.9% |
| GSM8K problems right, before and after | 537 to 536 | 381 to 382 |

The loop is safe but modest. It fixed about half of what it found and did no measurable harm. The coin-jar sentences, such as “5 coins are dropped in”, resisted every attempt. Checking earned its place: sixteen edits fixed their sentence but failed a damage check, and were thrown out.

## 7. Programming skills into a model

Can a whole program become part of the model? In round 7, eight random programs were compiled by Argot and written into one weight matrix of CODI, each under a made-up word.

The method is simple to state. The compiled sentence has an internal pattern inside the network. The edit makes the made-up word produce that same pattern. Each word is built from letter fragments that ordinary problems never use, so that normal text is left alone. If a skill fails its check, it gets a new word and is tried again.

Five of the programs had eight steps and compiled to one sentence. Two had eight steps and needed two sentences. One doubled the number and then added 5.

| Measure | Before | After |
| --- | --- | --- |
| Right answers when the word comes first, mean of eight skills | 0.2% | 96.9% |
| Right answers after another step, mean of eight skills | 0.8% | 92.1% |
| Problems using two of the new words | not tested | 240 of 240 |
| Ordinary words such as “dance” running a program | not tested | at most 1.3% |
| GSM8K problems right | 537 of 1,319 | 516 of 1,319 |

The weakest case was the doubling skill used after another step: 46.3%. The model itself managed only 71.3% on that problem when the steps were written out in plain sentences.

### What this does and does not show

This is a macro stored in the weights: a new word that stands for a program. It combines abilities the model already has. It does not give the model an ability it lacks. The word must also be about as long as the compiled sentence it replaces, because the pattern is copied piece by piece.

The cost to general maths was 1.6 percentage points, more than the limit of one point set in advance. That prediction failed.

## 8. Thoughts as values

If thoughts are the data type of a new kind of language, they should survive being passed around. Round 8 tested three properties.

### Handing a thought to another model

One model solved the first step of a problem. Its thought was then written into the other model, which had to finish a different problem from that number.

| How the thought was passed | CODI to Coconut | Coconut to CODI |
| --- | --- | --- |
| Raw, unchanged | 30.7% | 51.1% |
| Raw, rescaled to the receiver’s usual size | 49.0% | 63.0% |
| Translated by Argot | 56.6% | 72.8% |
| Translated, but to a wrong number | 3.2% | 1.0% |
| Receiver given the number as text instead | 86.8% | 98.8% |

Two differently trained models can share raw thoughts to a surprising degree. They were both built from GPT-2, which probably explains it; Section 9 tests that. Argot’s translation helps: it looks up which state the thought is, then hands over the receiver’s own version. Plain text still works best.

### Damage

CODI’s thoughts tolerate noise well. With random noise as large as the thought itself, accuracy fell only from 90.2% to 85.8%. Coconut’s fell from 57.5% to 39.8%. Random noise in 768 dimensions mostly points in directions that do not matter, so this is weaker evidence of robustness than it sounds.

### Blending

Mixing two thoughts mostly gives one value or the other, not a value in between. At a quarter of the way from one number to another, CODI still used the first in 86.5% of cases and the second in 0.3%. Near the halfway point it was unstable: 44.3% of answers fell somewhere between the two. So these thoughts behave more like switches than dials.

### Ideas this work does not yet support

People imagine neuralese languages that connect incompatible software, accept video and sound directly, pursue goals under constraints, or rewrite themselves while running. Nothing here tests those ideas. What the results do support is narrower: thoughts can act as typed values, programs can be compared by what they do rather than how they are written, and thoughts can be translated between related models.

## 9. Thoughts that are not numbers

Everything so far involved arithmetic. Is Argot a language learner, or just a good reader of numbers? Round 9 answers that with text worlds that contain no numbers at all.

### Decorative thoughts

The first two attempts found nothing to read, and that is a result in itself.

- **A released logic model.** A Coconut model trained on ProsQA logic puzzles answered 98% of 300 problems correctly. Replacing all six of its thoughts with another problem’s changed none of its answers. Dilgren and Wiegreffe had already reported that such models rarely need their thoughts.
- **A small model trained for this study.** It solved every held-out problem, but swapping its first thought moved only 17% of its answers in the first check.

In both cases the whole text stayed in view, so the model had no need to remember anything. Its thoughts were decorative. Argot refused the second model, as it should.

### An agent that must remember

The next agents read one sentence at a time and then lose it. Their only memory is one vector. They were graded on their answers and never told what the vector should hold.

Each agent lives in a random world. For example: “Ann is in the hall and has a lamp. Ann goes north. Ann takes the key. Ann tries the gate.” The questions ask which room she is in, what she has, or, in one world, how she feels. Some rules are conditional: the gate works only if she carries the right thing.

### The language it found

Four agents in three new worlds were tested once, with predictions locked in advance.

| World | True states | States found | Table entries right | Held-out questions the language answered |
| --- | --- | --- | --- | --- |
| 8 rooms, 5 things, first agent | 40 | 40 | 100% | 100% |
| 8 rooms, 5 things, second agent | 40 | 40 | 100% | 100% |
| 10 rooms, 6 things | 60 | 60 | 99.9% | 99.8% |
| 6 rooms, 4 things, 3 moods | 72 | 70 | 98.1% | 95.8% |

Argot also discovered that a thought has parts. It reported two parts, of 8 and 5 values, for the first world, and three parts, of 6, 4 and 3 values, for the last. For each sentence it worked out which parts change and what the change depends on:

- “Takes the lamp” overwrites one part and leaves the others alone.
- “Goes north” changes the room, depending only on the room.
- “Tries the gate” is conditional: what happens to the room depends on the thing carried.

Of these labels, 140 of 143 were correct. This is the kind of information a programmer gets from a type system, recovered from a private code that nobody designed.

### Programs

Programs of 60 sentences shrank to about five on average, with the same meaning in 98.2% of cases. Three of the four agents, which make small errors when reading 60 sentences in a row, were more accurate on the shortened version. The fourth was already perfect.

### Handing thoughts between strangers

In Section 8, raw thoughts could partly be shared between two models. The likely reason was that both grew from GPT-2. Two agents trained separately in the same world test that explanation, because they share no origin.

| How the thought was passed | First to second | Second to first |
| --- | --- | --- |
| Raw | 43.9% | 44.8% |
| Nothing passed | 45.6% | 46.1% |
| Translated by Argot | 100% (1,000 of 1,000) | 100% (1,000 of 1,000) |

Between strangers, a raw thought is worth nothing. A translated one is worth everything. The dictionary was built only by comparing what each agent’s states answer, so neither agent was changed.

## 10. Worlds too big to list

Up to this point Argot listed every state. Real models will never allow that. Round 10 used worlds with 48,000 states and let Argot see only 3,000 thoughts from each agent.

Each world tracks six visible things: the room, the thing carried, the hat, the mood, the weather and the friend being called. It also has a lever. Pulling it decides whether the gate works, and **no question ever asks about the lever**.

### Learning the parts instead of the states

Argot now treats each question as one part of the state. For every instruction and every part, it looks for the smallest set of parts that decides the new value. “Goes north” needs only the room. “Visits the trader” needs the thing and the friend.

This turns an impossible table into a few hundred small rules.

### Finding what nobody asks about

The gate then causes trouble. Two thoughts can look identical on every question, yet “tries the gate” moves Ann in one case and not in the other. Argot takes that as a sign of a hidden part.

It then designs an experiment: a short sequence of instructions whose outcome separates the surprising cases from the ordinary ones. In one world it chose “goes home, goes west, tries the gate”, then asked which room Ann was in. The outcome of that experiment becomes a new part of the state. It is the lever.

### Results

Three new agents in two new worlds were tested once. One of them often forgot the lever, so by the rules set in advance its results are reported but not interpreted.

|  | World A, first agent | World A, second agent | World B |
| --- | --- | --- | --- |
| Visible parts and sizes right | Yes | Yes | Yes |
| Hidden lever found | Yes | Yes | Yes |
| All six answers right after five steps, language alone | 100% | 100% | 99.95% |
| Goals reached, of 200 | 200 | 200 | 198 |
| Agent still knows the lever after five sentences | 99.6% | 98.8% | 77.7% |

### From goal to program

The language can also be run backwards. Given only an opening and a goal, such as a particular room, thing, hat, mood, weather and friend, Argot searches its own rules for a program that gets there. It does not consult the agent. The programs were about six steps long, and the agent reached the goal in 598 of 600 cases. Random programs of the same length never did.

### Handing over a life story

One agent lived through an opening and six instructions. Its state then had to continue in the other agent. Argot read the first agent’s state, including the lever, and wrote a program in the second agent’s language that recreated it.

| All six answers right, four steps later | First to second | Second to first |
| --- | --- | --- |
| Raw thought | 0.5% | 0% |
| Nothing passed | 2% | 0% |
| Recreated by Argot | 100% (200 of 200) | 100% (200 of 200) |

## 11. A model nobody built for this

The agents in Sections 9 and 10 were trained for this project. Round 11 used Othello-GPT, a network released by other researchers in 2023. It was trained only to continue lists of moves with legal ones. It was never shown a board, or told that one exists.

Earlier work had already shown that this model tracks the board, using probes trained on the true board. Argot was given no board, no colours, no rules and no number of parts. The true board was used only to score it.

### Finding parts by their effects

Argot asked which directions in a thought change the model’s answers. It then split those effects into independent parts. Real parts gave themselves away, because their readings snap to two or three values.

It also looked for parts that mean something only while another part is switched on. That is how it learned that a square has a colour only if it is filled.

### Results

Everything was learned and scored once on new games, with 11 predictions locked in advance. All 11 held.

| Measure | Result |
| --- | --- |
| Parts found, without being told how many | 96 |
| Inner squares whose colour was found (at least 95% exact) | 35 of 36 |
| Accuracy of the colours found | 98.7% |
| Squares with a filled-or-empty part (at least 99% exact) | 53 of 60 |
| Colour parts linked to the filled part of the same square | 31 |
| Rim squares whose colour was found | 0 of 28 |
| Colours found by splitting the thoughts instead of their effects | 0 |
| Colours found in an untrained network | 0 |

### Writing a disc into a thought

Argot flipped discs inside the model’s thought. The edit counted as right only if the model’s set of legal moves then matched the true rules for the changed board exactly.

| 1,000 cases each | Argot | Method told the true board | No edit |
| --- | --- | --- | --- |
| One disc flipped | 95.1% | 96.8% | 0.1% |
| Three discs flipped at once | 91.0% | 86.5% | 0.5% |

These tests used only discs whose colour Argot had found.

### Learning the rules of the game

Argot learned what each move does to each part by watching the model’s thoughts. Used alone, the language still had 98.4% of parts right after five moves, and 97.4% after ten. Its predictions of the model’s legal moves were weaker: an overlap of 0.83 after five moves, because the rim colours are missing.

Most colour parts simply swap between mine and yours each turn, so a check after the run looked only at captured discs. The rules got 94.4% of 32,266 captures right. Of the weight they gave to other squares, 90% fell on the line through the move and the disc, against 8% expected by chance. In effect, Argot had recovered how capturing works in Othello.

### What it missed, and why

A probe told the true board can read the rim colours. In development, though, changing them that way gave the right legal moves at most 35% of the time. The model seems to carry this information without using it as one simple switch at that depth, so a method based on effects does not find it.

### Where it did not transfer

The same script was also run, with no prediction made, on a second Othello model that had been trained on human games. It found no disc colours, and a reliable filled-or-empty part for only two squares.

Random games are unlike the ones that model was trained on, and its favourite move is legal only 79% of the time there. So a second locked test, round 11b, used games drawn from the model’s own play, where that figure is 93% to 99%.

The result was the same: no disc colours. Unfamiliar games were not the reason. Only one of the three predictions held. The model does respond to its board, because flipping a disc made 77% of newly legal moves more likely and 74% of newly illegal ones less likely.

A check afterwards points to the cause. Even a probe told the true board reads this model’s colours poorly, at every depth.

| Best depth, inner squares | Average correlation with the true colour | Colours above 0.8 |
| --- | --- | --- |
| First model, random games | 0.97 | 36 of 36 |
| Sister model, its own games | 0.64 | 0 of 36 |

Argot finds switches when a model has clean ones. This model seems to keep a blurred board instead, which Argot could not read by itself. Section 12 returns to it.

## 12. Reading a blurred mind

Round 12 went back to the sister model, where Argot had found nothing. The idea was to lend it a language. Both models can follow the same games, and Argot already had a language learned from the first one without a board.

### Confidence instead of switches

The borrowed language labelled each game. A simple reader then learned to find each part in the sister model’s thoughts, and to say how sure it was. Those confidences were honest: on readings where it was about 85% sure, it was right 82% of the time.

### A running belief

A single reading was right for only 80.5% of discs. Argot’s learned rules, started from one early reading and then run without looking again, did about as well. Combining them worked far better. The rules carry the confidences from move to move, and each new reading corrects them. While it runs, this belief uses only the sister model’s thoughts, the moves played and the language.

| Filled inner discs, 300 new games | Right |
| --- | --- |
| Reading alone | 80.5% |
| Rules alone | 80.0% |
| Small network told the true board, reading one thought at a time | 81.1% |
| Running belief | 90.7% |
| The clean model’s own parts, for comparison | 96.9% |

The belief also uses the moves played, which the told network did not see. It is somewhat too sure of itself: at 99% confidence it was right 94% of the time.

### Catching the model’s mistakes

The sister model’s favourite move was illegal in 6.2% of positions. Argot asked its language whether each move was legal on the board it believed in. That separated illegal favourites from legal ones with a score of 0.84, where 0.5 is chance and 1 is perfect. The model’s own confidence scored 0.68.

Used as a second opinion on every move, the belief removed almost a third of the illegal favourites and left 97% of the legal ones unchanged.

| Correction | Illegal favourites removed |
| --- | --- |
| Second opinion from the belief | 30.6% (95% interval 26.8 to 34.4) |
| Second opinion from the reading alone | 15.1% |
| Second opinion from the rules alone | 13.5% |
| Second opinion from another game’s belief | None (8.4% more) |
| Editing the thought towards the belief | 6.9% (95% interval 2.4 to 11.4) |
| Random edits of the same size | None (2.5% more) |

Rewriting the thought itself was weak. Even with the clean model as teacher it removed only 13.1%, and that was the one prediction of nine that failed.

### What this does and does not show

Argot can now read a model that has no clean switches, if a related model with clean ones can lend it a language. It has not learned a language from a blurred model alone.

## 13. Why a blurred language cannot clean itself

Round 12 needed a clean model to lend its language. Round 13 asked whether Argot could manage with the sister model alone.

### Three ways that failed

These were development attempts, not locked tests.

- **Starting from effects.** The method of Section 11 gave parts that matched the colours of the inner squares with an average correlation of only 0.34.
- **Inventing a language from the answers.** Argot gave every played square a slot and had to predict the model’s answers. It predicted them without ever learning that discs flip.
- **Rules shaped as one network.** Even when told every true board, these reached 76% of discs. The small trees used in earlier rounds reached 92%.

### Teaching itself from a rough start

Argot was then given a small amount of help: 100 games with true boards, used to train a rough reader. That reader labelled 8,500 more games, and Argot learned rules from its own running belief, twice over. If the blur were random noise, averaging over that many games should have removed most of it.

| Filled discs, 400 new games | Right |
| --- | --- |
| Rough reader | 80.6% |
| Belief with rules learned from the 100 true games | 85.2% |
| Belief with self-taught rules | 83.1% |

Self-teaching made the language worse than the 100 true games did.

### The blur is not noise

The self-taught rules had learned something else: the model’s own mistakes. They were run from the opening position, without looking at the model’s thoughts. They were then compared with a separate reading of the model, taken at another depth and trained on other games.

| Rules alone | Learned from true boards | Self-taught |
| --- | --- | --- |
| Agree with the reading of the model | 72.6% | 81.5% |
| Make the same mistake where that reading is wrong | 34.7% | 48.4% |
| Are wrong where that reading is right | 19.1% | 11.2% |

So much of the blur is systematic. The model appears to follow slightly wrong rules of Othello, and Argot learned those rules, not the real ones. All five locked predictions held.

This is a limit and a use at once. A language learned from a model alone describes what the model believes, not what is true. It can show where a model is reliably wrong, but correcting that needs something from outside.

### How much outside help is enough

Very little. This comparison had no prediction attached.

| Games with true boards | Reader | Rules alone | Belief |
| --- | --- | --- | --- |
| 100 | 80.6% | 76.6% | 85.2% |
| 300 | 82.4% | 85.4% | 89.5% |
| 1,000 | 83.4% | 92.2% | 92.9% |

## 14. A bug report on a model’s rules

Round 13 showed that a self-taught language copies the model’s own mistakes. Round 14 put that to use. Argot learned the sister model’s rules, and each rule was then tested on a true board with a single move. This separates wrong rules from wrong starting information.

In Othello, a move flips a line of the opponent’s discs only if the line is closed, with one of the player’s own discs at the far end.

### What the model gets wrong

Two sets of control rules were learned in the same way: one from true boards, and one from true boards with random errors added. A blind spot in the method would show up in those too.

| An opponent’s disc that is | Should it flip? | Model’s rules wrong | Rules from true boards wrong | With random errors added |
| --- | --- | --- | --- | --- |
| First in a closed line | Yes | 5.1% | 0.9% | 1.1% |
| Second in a closed line | Yes | 14.3% | 2.0% | 2.2% |
| Third in a closed line | Yes | 30.9% | 3.4% | 4.1% |
| Fourth or further in a closed line | Yes | 53.7% | 10.2% | 12.2% |
| First in an open line | No | 21.0% | 1.6% | 1.7% |

In plain words, the report has two entries:

1. **It often flips discs without checking that the line is closed.** A separate reading of the model’s thoughts had such a disc wrong 4.3% of the time before the move, and 20.7% after it.
2. **It forgets the far end of long lines.** This showed in play. Illegal moves that would be legal only if a fourth or further disc had not flipped got more than 1% probability 15.4% of the time. For ordinary illegal moves the figure was 1.8%.

The first bug was not shown as clearly in play. In development, the illegal moves it would explain were mostly no more likely than those from other wrong discs.

### Which bug matters

Because the model’s rules are now a program, one bug can be corrected at a time. The patched program was run from the opening, without looking at the model’s thoughts.

| Program | Discs right |
| --- | --- |
| The model’s rules | 81.9% |
| Far misses corrected | 82.5% |
| Near misses corrected | 83.0% |
| All false flips corrected | 90.3% |
| Rules learned from true boards | 95.5% |

The far misses are the most striking bug and matter least, because long lines are rare. False flips of every kind matter most.

### The report did not make better lessons

The patches fix Argot’s copy of the rules, not the model. To change the model itself, its weights were briefly trained on its own preferences with the illegal moves removed. Lessons taken only from positions after long captures cut illegal favourites from 7.9% to 7.2%. The same number of random lessons cut them to 7.3%. Lessons at every position of 4,000 games, run without a prediction, reached 6.7%.

All six locked predictions held, including the one that targeted lessons would not beat random ones. Argot can say what is wrong with this model far better than it can repair it.

## 15. An ordinary language model

Every model so far was built to keep a state, or needed one to play. Round 15 used Qwen2.5-1.5B, a general-purpose language model, as released. It read short stories about three people in four rooms, such as “Emma goes to where David is”, and was asked where someone was.

Recent work on larger models reported that they do not keep a running picture of who is where. They gather it at the last word, once they know the question (Tang et al., arXiv:2605.30233).

### No running state to read

Thoughts were moved between two stories that ended with the same sentence but began differently. The person asked about did not move in that sentence. If a running state existed, the last sentence would carry it.

| Thoughts swapped | Answer follows the other story |
| --- | --- |
| Whole last sentence, every layer | 0% |
| Opening sentences, every layer | 100% |
| Last word of the question, every layer | 99% |
| Last word of the question, layer 12 of 28 | 0% |
| Last word of the question, layer 24 of 28 | 96% |

The answer is put together late, at the end of the question. For this kind of model there is no thought in mid-story that says where everyone is, so Argot has none to read.

### The bug report

The model’s rules could still be learned from its answers. With no movement it recalled every room correctly. It never invented a move after “does not go”, “stays where she is” or “calls on the phone”. Real moves were another matter.

| Sentence | People who moved, placed correctly |
| --- | --- |
| A goes to the garage. | 67% |
| A is now in the garage. | 100% |
| A sends B to the garage. | 57% |
| B is now in the garage. | 100% |
| A goes to where B is. | 50% |
| A brings B over to where A is. | 48% |
| A and B swap places. | 32% |

There are two different bugs. The first is only wording: “goes to” often fails to register, and “is now in” always does. The second is deeper. When a sentence points at a room through a person, the model has to look up a current state, and it does not have one. In development, no rewording fixed that.

### Argot as a runtime

So Argot kept the state instead. It learned a small table of rules from 12 labelled examples of each kind of sentence. It then followed the story itself, and either rewrote each sentence so that the room was named, or added a single line at the end saying where everyone was.

| Five-sentence stories, right answers | Qwen2.5-1.5B |
| --- | --- |
| The model alone | 56% |
| Reworded, without a state | 56% |
| Each sentence compiled through Argot’s state | 94% |
| A note of Argot’s state at the end | 99% |
| A note of a wrong state | 54% |

All eight locked predictions held, on names and rooms the model had not been tested with before. Argot does the tracking here. The model only has to read the result.

### A second family

The same script was run on SmolLM2-1.7B, with no predictions. It also showed no running state (0% for the last sentence) and failed on sentences that point through a person (35% right). But “goes to” worked almost perfectly (98%), so the wording bug belongs to Qwen.

The runtime helped it much less: from 46% to 58% with compiled sentences, and to 66% with the note. The note gives this model two statements about each person, and it often keeps the older one. A bug report, and a repair, belong to one model at a time.

## 16. Ordinary sentences

In round 15 Argot was told what type each sentence was. Round 16 removed that help. Qwen2.5-1.5B read each sentence itself and wrote it in Argot’s small language:

- “Emma strolls to the library” becomes `Emma -> the library`.
- “David seeks out Sarah” becomes `David -> where Sarah was`.
- “Emma hums a song” becomes `nobody moves`.

Argot then ran the program and kept the state. The model does the reading and Argot does the remembering. The only teaching was twelve worked examples in the prompt.

The rivals were the same model answering directly, the same model shown the twelve examples as rooms before and after, and that model keeping its own notes after every sentence.

### Results

The test used 31 wordings, three names and four rooms that this setup had not been tried on.

| People placed correctly | Three sentences | Five | Eight |
| --- | --- | --- | --- |
| Model alone | 62% | 42% | 46% |
| Model with examples, whole story at once | 52% | 33% | 28% |
| Model keeping its own notes | 51% | 33% | 25% |
| Model reads, Argot remembers | 72% | 72% | 66% |
| Argot running another story’s readings | 31% | 26% | 28% |

At five sentences the gain over the best rival was 30 points (95% interval 22 to 38). Six of the seven locked predictions held. The thresholds had been lowered after a rehearsal on easier wordings and before the test, and one result cleared its bar by only 0.2 points.

Keeping its own notes did not help the model. It could often say what a sentence means, but could not reliably apply that meaning to a list of rooms. That second step is what a program does well.

### How it misreads

The prediction that failed was that 70% of single sentences would be read exactly right. The result was 67.7%. A second look, after the test, sorted the errors.

| Reading | Share |
| --- | --- |
| Exactly right | 65% |
| Right move, plus an extra one | 12% |
| Misses the move | 10% |
| Moves someone when nobody moved | 8% |
| Moves the wrong person | 5% |

Some slips are easy to understand. “David climbs the steps and enters the library” became `David -> the steps`. “Sarah dreams of the garage” sent Sarah to the garage.

### The second model

SmolLM2-1.7B, run without predictions, also gained: from 41% to 56% at five sentences, and from 42% to 54% at eight. That is the state Argot kept. When the model was asked to answer from Argot’s note, it lost most of the gain, as in round 15. For that model it is better to read the answer from Argot directly.

## 17. Checking every reading

In round 16 Argot accepted each reading as it came, and a wrong one stayed in the state. Round 17 put a generate, verify and repair loop around every sentence.

- **Generate.** The sentence is translated eight times, with the people and rooms renamed differently each time, and each result is renamed back.
- **Verify.** A true reading does not depend on names. The reading most versions agree on wins, provided it makes sense.
- **Repair.** Unlabelled sentences go through the same check. Those read the same way all eight times become extra worked examples, and a second prompt built from them also votes.

No step uses a right answer beyond the twelve examples of round 16. The 33 test wordings were written and hashed before the checker was built.

### Results

|  | Single translation | Renaming and voting | Whole loop |
| --- | --- | --- | --- |
| Sentences read exactly right | 73.2% | 80.3% | 81.8% |
| People placed, five sentences | 76.1% | 82.2% | 83.3% |
| People placed, eight sentences | 67.8% | 73.9% | 73.3% |

The model alone placed 51.7% at five sentences and 46.1% at eight. Giving it the same eight renamings and a vote did not help (51.1% and 45.0%). Its trouble is not random slips in the answer.

Five of the seven locked predictions held. The gain at five sentences was 7.2 points, not the 8 predicted (95% interval 2 to 12). At eight sentences it was 5.6 points, with an interval that includes zero.

The repair step added almost nothing for this model. Only 86% of the examples it taught itself were right, where at least 90% was predicted. One of them read “almost goes to the barn, then changes her mind” as going to the barn.

On SmolLM2-1.7B, run without predictions, the loop helped more. It went from 68% to 82% on single sentences, from 67% to 77% at five sentences, and from 58% to 68% at eight. There the repair step did most of the work.

### What the check cannot catch

After the loop, 26 of the 33 wordings were read right every time and 5 were read wrong every time. Only 2 were mixed. The loop had removed most of the random slips. What remained was consistent misunderstanding.

“Mark drops Nina off in the hall and returns” was wrong under every set of names. Among readings backed by at least 90% of the votes, 7% were still wrong.

This is the lesson of Section 13 again, in ordinary language. Agreement with itself removes a model’s noise, but not its mistaken beliefs. Those need a check from outside.

## 18. Asking a person, as rarely as possible

What was left after round 17 needed a check from outside. In round 18 Argot could ask what a wording means. The answer went into a phrasebook, as the sentence with its people and rooms taken out, together with its meaning. A wording in the book was never asked about or translated again.

The person was a stand-in: a program that knew the true meanings. No human took part.

### When to ask

The hard part is knowing when a reading is doubtful. Two alarms were compared.

- **Split votes.** Fewer than 90% of the eight renamed versions agree. This needs one model.
- **A second opinion.** SmolLM2-1.7B reads the same sentence, and the two models disagree.

The 38 test wordings were written and hashed before any of this was built.

| Argot asks | Questions, of 38 wordings (five / eight) | People placed, five sentences | People placed, eight sentences |
| --- | --- | --- | --- |
| Never | 0 | 68.3% | 73.3% |
| About wordings chosen by lot | about 14 | 78.6% | 81.7% |
| When votes split | 14 / 14 | 93.9% | 91.7% |
| When the two models disagree | 14 / 16 | 96.1% | 92.5% |

The model alone placed 46.7% and 40.0%. Asking about every wording would give 100% by construction, so it is not a result.

Six of the seven locked predictions held. The one that failed said a second model would not be needed. It did slightly better than split votes at both lengths, though the difference is small enough to be chance. In both rehearsals it had done worse.

Wrong answers did damage but were survivable. With one answer in ten wrong, split votes still gave 90.2% and 88.5%.

### Answers belong in a book, not in the prompt

Answered wordings were also tried as extra worked examples for the model. Twenty-two of them made no difference to new wordings (74.6% of sentences read right with or without them). In development, fifteen made things worse, from 83% to 71%. An answer settled its own wording for good and taught nothing about others.

### What this adds up to

The model reads, a program remembers, a vote raises doubts, and a person settles them once. With 14 short answers, a model that placed under half of the people after five sentences became part of a system that placed 94% to 96% of them.

The wordings came round several times in each test, which is what makes a phrasebook pay. On text where almost every sentence is worded differently, it would ask far more often.

## 19. What failed

Counting the completed locked tests of rounds 2 to 18, 122 of 146 predictions held. That count leaves out round 1 and Coconut’s round 4 run, where the extractor refused and the claims failed outright.

| Round | Predictions held | What failed |
| --- | --- | --- |
| 1 | Extraction failed | The extractor refused all four models it should have read, because it grouped thoughts by similarity |
| 2 | 8 of 11 | One wrong table entry made the language of one model look larger than it was |
| 3 | 12 of 13 | 32-step programs needed 2.46 word problems on average, not under 2 |
| 4, CODI | 10 of 11 | Beat the best baseline by 10 points, not the predicted 15 |
| 4, Coconut | Refused | A cutoff of 60% measured 57% by chance |
| 4b, Coconut | 8 of 11 | 89.2% accuracy, not 95%; learned meanings less reliable than predicted; worse than the model on new wordings |
| 5 | 5 of 6 | The model already understood some of the “new” phrasings |
| 6 | 4 of 6 | On CODI, 44% of misreadings fixed, not 60%; a gain of 23 points, not 25 |
| 7 | 5 of 6 | General maths fell 1.6 points, not under 1 |
| 8 | 4 of 4 |  |
| 9 | 5 of 8 | In the three-part world, 70 of 72 states found and 95.8% of questions answered, not 98%; a shuffled control was accepted |
| 10 | 5 of 7 | 86.1% of rules scored right, not 97%; 40-step programs shortened to 17 to 19 steps, not under 16 |
| 11 | 11 of 11 | No prediction failed, but no rim colours were found |
| 11b | 1 of 3 | No colours found in the sister model, not 18; a probe told the board read none of them above 0.8, not 30 |
| 12 | 8 of 9 | Editing thoughts with the clean model as teacher removed 13.1% of illegal favourites, not 15% |
| 13 | 5 of 5 | No prediction failed, but the goal did: the language could not clean itself up |
| 14 | 6 of 6 | No prediction failed, but the bug report did not make better lessons than chance, as predicted |
| 15 | 8 of 8 | No prediction failed, but there was no running state to read, and the runtime helped a second model far less |
| 16 | 6 of 7 | 67.7% of single sentences read exactly right, not 70% |
| 17 | 5 of 7 | 86% of self-taught examples right, not 90%; a gain of 7.2 points at five sentences, not 8 |
| 18 | 6 of 7 | Split votes did not match a second model as the reason to ask: 93.9% against 96.1%, and 91.7% against 92.5% |

Two runs were killed for lack of memory and replayed with smaller batches. In round 3, every number from the first attempt came out identical. In round 5, the first attempt had produced no results.

Two of the round 9 misses were followed up afterwards, so these explanations are not locked results.

- **The missing states.** Each had appeared only twice in the sample, below the minimum of four. With three times as many thoughts, Argot found all 72 states and got every table entry right.
- **The accepted control.** The control was faulty. By then, states were defined purely by consequences, so shuffling the thoughts only changed the order in which they were examined, and the same language came out. A control that truly scrambles each thought was refused.

Both round 10 misses had one cause, also found afterwards. One or two stray answers in 3,000 stopped Argot from recognising that most instructions leave the lever alone, though it had named the right part each time. With stray answers ignored, both agents in World A scored 245 of 245 rules, and 40-step programs shortened to about 12 steps with the same meaning.

## 20. Limits

- **Small world.** The released-model problems use whole numbers from 1 to 60 and up to three sentences, in patterns written by the author. The text worlds and stories are made up, with clean rules and one question for each visible part, and all their wordings were written for this work, not collected. Othello is also a closed world with exact rules. Nothing shows that thoughts about open-ended subjects divide so neatly.
- **Small, related models.** The two models that reason in vectors are both GPT-2 small with different training, and the two Othello models share one small design. The ordinary language models have 1.5 and 1.7 billion parameters. Larger ones are untested.
- **Same model in development and testing.** On the released models, locked tests used new data and wordings, not new models.
- **One author.** The same person, working with an AI assistant, designed the tasks, the method and the scoring. No one has reproduced the work independently.
- **Correct is not the same as faithful.** The language describes the model’s rule. On the arithmetic models it could not predict when the model would slip. On the blurred Othello model it could, to a degree, because many of that model’s mistakes follow rules of their own (Sections 12 to 14).

## 21. Conclusion

A model’s private thoughts can be turned into a small programming language, using only what those thoughts cause. On two released models the language was more accurate than the model it came from, ran programs far longer than the model can follow, exposed sentences the model had misunderstood, and guided repairs to the weights. Whole programs could also be installed as new words.

The main lesson is about method. Meaning came from consequences, not from resemblance. And checking mattered at every stage: for the language, for the programs, and for changes to the model itself.

The approach also worked where thoughts were not numbers, including on a released board game model that nobody had built for it. It failed on a sister model with a blurred picture of the board, and the reasons were instructive. That model could be read only with help from outside, and its mistakes were not random. They followed slightly wrong rules, which Argot could learn, list and test. Repairing them in the model itself remains largely unsolved. Two ordinary language models went further still. In the tests used here they kept no running state at all. Argot could still learn which sentences they misread, and could keep the state on their behalf. That helped one of them greatly and the other only a little. It also worked, less accurately, when the model translated ordinary sentences into Argot by itself: the model read, and the program remembered. Checking each reading against renamed copies of itself removed random slips but not consistent misunderstandings. Those took a few answers from outside, kept in a phrasebook. The open question is whether that division of labour survives real tasks, where the parts of the state are not known in advance.

## 22. Reproduction

All code, locked predictions, file hashes and raw results are in the `argot` package. Rounds 1 and 2 are in the main folder, round 3 in `codi`, rounds 4 and 4b in `multi`, round 5 in `patch`, round 6 in `loop`, round 9 in the words folder, round 10 in the big folder, round 11 in the othello folder, round 12 in the blur folder, round 13 in the alone folder, round 14 in the bugs folder, round 15 in the language folder, round 16 in the reader folder, round 17 in the gvr folder, round 18 in the ask folder, and rounds 7 and 8 in `skill`. Everything ran on two CPU cores.

This work was developed with an AI assistant working under the author’s direction. Copyright 2026 Brett Goodwin. All rights reserved.
