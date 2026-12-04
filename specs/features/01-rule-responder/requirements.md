# Feature 1: Rule Responder — Requirements

## Overview
The app runs a terminal chat loop that reads one line of user input at a time, matches it against an ordered table of regular-expression rules, prints a reply, and stops cleanly when the user types `bye` or `goodbye`.

## Functional Requirements

1. **Interactive Chat Loop**
   - Running `python3 src/main.py` starts the chat loop, prints a short startup banner, and prompts the user (`You: `), reading one line per turn.
   - Each bot reply is printed as `Bot: <reply>`.
   - When the user types `bye` or `goodbye` (case-insensitive, ignoring leading/trailing whitespace and optional trailing `!` or `.`), the app prints the farewell reply and exits cleanly.
   - If the input stream ends unexpectedly (EOF / Ctrl-D) or is interrupted (Ctrl-C), the app exits gracefully without a traceback.

2. **Empty Input Handling**
   - If the user enters an empty string (`""`) or whitespace-only input (`"   "`), the app replies:
     `Say something and I will reply.`

3. **Case-Insensitive Rule Matching (9 Rules)**
   - Matching ignores letter case (`"HELLO"`, `"hello"`, and `"HeLLo"` are treated identically).
   - Rules are checked in order; the first matching pattern determines the reply.
   - The rule table supports at least eight rules (nine defined here):
     1. **Name capture:** Messages like `"my name is Ada"` produce `"Nice to meet you, Ada."` (ignoring trailing punctuation like `"."` or `"!"`).
     2. **Farewell:** Messages containing `bye` or `goodbye` produce `"Goodbye! Have a great day."`.
     3. **Bot identity:** Messages asking `"who are you"`, `"what are you"`, or `"what is your name"` produce `"I am a CS 212 rule-based chat bot."`.
     4. **Capabilities:** Messages asking `"what can you do"` produce `"I can match patterns to reply to greetings, thanks, your name, and questions about me."`.
     5. **Well-being:** Messages asking `"how are you"` produce `"I am doing well, thanks for asking!"`.
     6. **Thanks:** Messages containing `thanks` or `thank you` produce `"You're welcome!"`.
     7. **Help:** Messages containing `help` produce `"Try saying hello, telling me 'my name is ...', asking who I am, or typing 'bye' to exit."`.
     8. **Greeting:** Messages containing `hello`, `hi`, or `hey` produce `"Hello! How can I help you today?"`.
     9. **Apology:** Messages containing `sorry` or `apologize` produce `"No worries at all!"`.

4. **Priority on Overlapping Matches**
   - More specific rules (such as name capture) appear before general rules (such as greetings), so `"Hello, my name is Ada"` replies `"Nice to meet you, Ada."`.

5. **Fallback & Crash Safety**
   - If no rule matches, the app returns the fallback reply:
     `"I'm not sure how to reply to that yet. Try saying 'help' or telling me your name."`
   - The app never crashes on unexpected input (numbers, symbols, punctuation-only strings, or regex metacharacters such as `.*+?[]()`).
