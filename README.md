# AZ4C Campus Assignment, Level 4: HR policy assistant

Welcome. This is the level 4 problem in AZ4C's campus drive. It should take **about 15 to 20 hours**, and you have
**4 days** to submit it. You only need free tools: Python 3.10 or newer, Git and a GitHub account. A free local
model (Ollama) is optional.

Level 4 is hard on purpose. **An unfinished solution with clear reasoning can score more than a finished level 1.**
If you run out of time, stop, and write down what works, what doesn't, and what you would do next.

> **Keep the `assistant` folder and its function names as they are.** Our hidden tests run your code through
> them, so a renamed or moved folder can't be graded. Add your own files and modules around them. We grade
> one problem: if you started another level first, delete that level's folder before you hand in.

## The business problem

Tarangini Softworks (a made-up company) has 1,200 employees and a long employee handbook: 25 chapters, over 100
numbered sections, tables and appendices. Every day HR answers
the same questions: "How many leaves do I have?", "Can I work from home on Friday?", "What is the hotel limit in
Pune?". The answers are all in the handbook, but nobody reads it.

HR wants an assistant that:

1. answers **only from the handbook**, never from general knowledge;
2. says **which section** the answer comes from (for example "4.2 Earned leave"), so people can check it;
3. replies **"Please ask HR"** when the handbook doesn't cover the question, instead of guessing.

A wrong answer here is worse than no answer: an employee who is told the wrong notice period can lose money.

## Get started

```bash
python data/generate.py --me your.email@example.com   # use the email your invitation was sent to
pip install -r requirements.txt
python -m pytest            # the sample tests: they fail until you write your code
```

`generate.py` makes **your own** `data/handbook.md` and `data/sample_qa.json`. Every student's handbook has
different numbers, so please use the email your invitation was sent to.

Read the handbook before you write code. Look for the tricky parts: an old policy replaced by a new one, exceptions,
tables, sections that look alike, worked examples.

## Step 1: research first (RESEARCH.md)

Before you build, find out how this is usually done, and fill in `RESEARCH.md` (one page). Compare at least:

- **Chunking:** how to split a long document (by heading, by fixed size, with overlap...). What goes wrong with each?
- **Retrieval:** keyword search (for example BM25), vector search (embeddings), and hybrid (both). Which fits a
  handbook full of numbers and section names?
- **Stopping made-up answers:** how does your assistant know when the handbook doesn't answer the question?
- **Your test set:** write **at least 20 questions** with the right answer and section (include some the handbook
  does not cover, and some phrased differently from the handbook). Report your own accuracy on them.

## Step 2: build the assistant

Write `answer(question)` in `assistant/qa.py`. Its docstring is the contract:

```python
answer("How many earned leaves do I get?")
# {"answer": "You get 18 days of earned leave a year.", "section": "4.2 Earned leave"}

answer("Does the company pay for my gym?")
# {"answer": "The handbook does not cover this. Please ask HR.", "section": None}
```

You choose the method. Some options:

- **No model:** keyword retrieval plus rules to pull out the right sentence. Free, fast, and you can explain every
  answer.
- **With a model:** retrieve the right sections, then ask a model to answer from them only. `assistant/llm.py` calls
  any OpenAI-compatible endpoint (Ollama on your laptop is free; Azure for Students also works). Read its docstring.

You may use any library (list it in `requirements.txt`). Two rules:

- Always read the handbook with `load_handbook()`: we test on a handbook you have not seen (same sections, different
  numbers), so answers typed into your code will be wrong.
- We test with **our own model settings** (`LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`), so don't hard-code yours, and
  never commit an API key.

## Deliverables

1. A **public GitHub repository** with your code, your own tests in `tests/`, and this README with your notes below.
2. `RESEARCH.md`, filled in.
3. A **video of at most 5 minutes** (screen and voice): run your assistant on a few questions, including one it
   should refuse, and explain one design choice in your own words. Upload it unlisted to YouTube, Loom or Google
   Drive.

## How we score (100 points, plus a level 4 bonus of 15)

| Part | Points |
| --- | --- |
| Hidden tests: 30 questions on a handbook you haven't seen (right fact, right section, "ask HR" when it isn't there) | 50 |
| RESEARCH.md: what you compared, what you chose and why, your accuracy on your own test set | 15 |
| Video | 15 |
| Code quality | 10 |
| Your own tests | 5 |
| README notes and an honest AI-use note | 5 |

In the hidden tests, **a made-up answer to a question the handbook doesn't cover costs you points**; "Please ask HR"
does not. Some questions are phrased differently from the handbook, some have two parts, and some try to trick the
assistant.

## Rules

- Your own work. AI tools (ChatGPT, Copilot, others) are allowed: say how you used them in your notes. Be honest: it
  counts, and you must be able to explain your code in the video.
- Don't edit the generated data files. Don't commit API keys.

## Submit

Push your work to a public GitHub repository, then use the submit link in your invitation email to send us the
repository link and the video link before the deadline.

## Your notes

### Run on Windows

Extract the ZIP, open the project folder in VS Code, and open a terminal in the folder containing this README. Replace the example address below with the email that received the invitation. Run these commands using Python 3.10 or newer.

```powershell
py -m pip install -r requirements.txt
py data/generate.py --me "your-invitation-email@example.com"
py -m pytest -q
py -m assistant
```

On macOS or Linux use `python3` in place of `py`. Type a question at the prompt and press Enter. A blank line exits. For one question, use `py -m assistant "How many casual leaves do I get in a year?"`. The assistant runs locally without a model, account, or API key.

### Design and limitations

Sections 5.1 and A.1 contain conflicting work-from-home rules. The index admits numbered active sections and the abbreviation glossary. It skips the archive and worked examples. Each paragraph retains its section heading. Each table row retains its column labels, so G2's meal allowance and hotel limit stay distinguishable. The retrieved text supplies the answer. For hotel limits in named premium cities, the program reads the rate and percentage before calculating the amount.

Rare terms receive more weight than common ones. An unfamiliar word or low evidence coverage usually leads to a refusal. Similar wording can still describe different situations, and a familiar topic alone cannot establish that a rule applies. With more time, I would evaluate on independently written questions and improve handling of exceptions, shared context across clauses and unfamiliar paraphrases.

### Screen-and-voice demo outline (about three minutes)

1. Show the generated handbook and run the tests.
2. Ask “How much is the lodging cap per night for G3 in Mumbai?” Compare the result with the row and city adjustment in section 6.2.
3. Ask “How long is probation and what is the notice period for a manager?” Point out the two facts and the citation for the first part.
4. Ask “Can my pet join the health insurance?” Explain why the assistant declines.
5. Show one design choice in the code and describe a limitation in your own words.

### AI-use note

ChatGPT drafted the implementation, tests, research comparison and README, ran the checks on generated demonstration handbooks, and revised retrieval after test failures. The reported accuracy comes from those local checks. Before submission, update this note with any changes or verification you personally perform.

### Additional validation

The revised version includes `tests/test_stress.py`: 17 regression/adversarial question types and eight sample question types on each of five separately generated handbooks. The full local suite passed 158 tests. The public API and generated files were not changed. The extra intent rules are deliberately narrow; unfamiliar paraphrases or unsupported situations may still require HR. The local results do not establish official hidden-test accuracy.


### Manual CLI follow-up
The user's Windows CLI verification exposed four paraphrase gaps despite the earlier 158 passing tests. ChatGPT revised the plural weekday and grade matching, leave abbreviation handling and shared entitlement splitting, and added four regression cases across five generated handbooks (20 additional checks). The revised local suite passed 178 tests. This is not a guarantee of official hidden-test results.

### Personal verification

I personally executed the assistant and its automated tests on my Windows laptop using VS Code. I manually tested policy questions, exceptions, abbreviations, unsupported requests and prompt injection attempts. My manual testing identified four retrieval issues, which were subsequently corrected with ChatGPT's assistance. I retested the revised implementation and verified that all 178 automated tests passed in 0.70 seconds and that the previously failing questions returned the expected policy information.
