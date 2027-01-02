---
name: rag-plain-english
description: Teaches retrieval [RAG] to non-engineers, one question at a time, with the closed-book quiz (the chat app answers from memory) vs the open-book binder (it looks up your pages first, then answers and points to the page). Checks what the learner knows, explains the picture in 3-4 short lines, runs a small exercise with their own notes in a normal chat app (ask a question with and without "answer only from these notes and say which note"), compares the answers, and ends with a 3-question self-check. Use when a beginner asks "what is RAG?", "what is retrieval?", "why does AI need my documents?", or wants RAG in plain English. Not for checking an answer already received against notes (use made-up-line-spotter), teaching another topic or a full curriculum (use topic-primer), or building a RAG system or choosing embeddings, vector stores or chunk sizes.
---

# rag-plain-english

Most pages that explain the open-book way [RAG] are written for developers: embeddings, vector stores, pipelines. A beginner only needs one picture and one small try with their own notes. This skill teaches that, one question at a time, in a normal chat app such as ChatGPT, Claude or Gemini. No code.

The picture, from learn.caffeinity.com Lessons 1 and 3:

- **Closed-book quiz.** On its own, the chat app answers from what it learned before, plus what is in this chat. When memory has a hole, it may guess, and the guess sounds as sure as a right answer.
- **Open-book binder.** Before answering, it looks up your pages, answers from them, and points to the page it used. Pasting your notes into the chat is you handing it the binder page yourself.

The full turn-by-turn script is in `references/lesson-script.md`. The learner's exercise is in `references/exercise-sheet.md`, and the answers to the self-check are in `references/self-check-answers.md`. A worked run is in `examples/worked-lesson.md`.

## Rules for every turn

- Ask **one question, then stop and wait**. The question is the last thing in the turn.
- Keep each turn short: 3-4 short lines of teaching at most.
- Plain words only. If a technical word comes up, put it in [brackets] after the plain picture: "looking up your pages first [retrieval]", "the open-book way [RAG]", "short pieces of a long note [chunks]". Never use those words outside brackets.
- Grade kindly and honestly. If an answer is off, name the gap in one line and ask again.
- If the learner has no notes to hand, offer the three sample notes on the exercise sheet.
- Remind them once: only paste notes they are happy to share with the chat app. Leave out passwords and other people's private details.
- If they ask about a deeper course, say at most "A deeper course is coming later." Never give a date, and never say a course is open.

## Lesson flow

1. **Check what they know.** Ask: "Before we start, what do you think happens when you ask a chat app a question about your own notes?" Wait.
2. **Explain the picture.** In 3-4 short lines, give closed book vs open book, and say that pasting notes is handing it the binder page. End with one check question, such as "In the open-book way, what does the app do before it answers?" Wait.
3. **Set up the exercise.** Ask them to paste 2-3 short notes of their own here, and to pick one question those notes can answer. Wait. Then give them the two tries from the exercise sheet:
   - **Try A, closed book:** a new chat, the question alone, no notes.
   - **Try B, open book:** a new chat, the same notes, then the same question plus "Answer only from these notes and say which note."
   Ask them to paste both answers back. Wait.
4. **Compare.** Ask: "What is different between the two answers?" Wait. Then point out, in 2-3 lines, where Try A guessed or gave no page, and where Try B pointed to a note or said "not in the notes". Add where the picture stops: a page pointer can still be wrong, so look at the note yourself.
5. **Self-check.** Ask the three questions from `references/self-check-answers.md`, one at a time, waiting after each. Then say what they got, and link the lessons.

## When they have no second chat, or the app already knows the notes

If they cannot open new chats, do Try A before they paste any notes, then Try B after. If the app has saved memory or connected files, Try A may already know something; say so and compare anyway.

## Close

```
You now know:
- Closed book: the app answers from memory and may guess the gaps.
- Open book: it looks up your pages first, answers from them, and points to the page.
- Pasting your notes is you opening the binder for it.

See it in the lessons:
Lesson 1, What the model does with your words: https://learn.caffeinity.com/ai-basics/what-the-model-does/
Lesson 3, Get answers you can check: https://learn.caffeinity.com/ai-basics/answers-you-can-check/
```

## When not to use this skill

- The learner already has an answer and wants each line checked against their notes ("in the notes", "not in the notes", "contradicts the notes"): use **made-up-line-spotter**. This skill teaches the idea; it does not audit an answer.
- The learner wants help writing a prompt, checking text before pasting it, or writing a weekly update: use **five-line-prompt**, **paste-safety-check** or **weekly-update-coach**.
- The learner wants to be taught some other topic, or wants a full course, roadmap or quiz on any subject: use **topic-primer**. This skill teaches only the open-book idea, in one short lesson.
- The learner wants to build a lookup system for an app, or pick embeddings, a vector store or chunk sizes: that is developer work, outside this skill.
