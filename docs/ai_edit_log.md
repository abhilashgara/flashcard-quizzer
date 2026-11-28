# AI Edit Log

**Instructions:** Use this document to track all your interactions with AI assistants during the project. This log will help you reflect on your AI collaboration process and demonstrate your learning journey.

## How to Use This Log

For each AI interaction, create a new entry with the following structure:

### Entry Template
```
## [Date] - [Brief Description]

**Context:** What were you trying to accomplish?
**AI Tool Used:** Claude/ChatGPT/Copilot/etc.
**Prompt/Request:** What exactly did you ask the AI?
**AI Response:** Summary of what the AI generated (don't copy entire code blocks)
**Changes Made:** What modifications did you make to the AI's suggestions?
**Reasoning:** Why did you make those changes?
**Outcome:** What was the final result?
**Lessons Learned:** What did you learn from this interaction?
```

---

## Example Entry

> This entry shows the expected level of detail. It does **not** count toward your five required entries. Delete it before you submit.

### 2024-01-15 - Flashcard Loader Validation

**Context:** I needed a module that loads flashcards from a JSON file and rejects bad data with a clear message instead of a traceback.

**AI Tool Used:** Claude Code

**Prompt/Request:** "Create `data_loader.py` with a function that loads flashcards from a JSON file. Support both a plain list of `{"front", "back"}` objects and a `{"cards": [...]}` wrapper. Raise a custom exception with a helpful message if the file is missing, the JSON is malformed, or a card has no `back`. Use type hints."

**AI Response:** Claude generated a `load_flashcards()` function and a `FlashcardLoadError` exception. It handled both JSON formats and a missing file, but it caught every exception with a bare `except:` and only checked for `front`.

**Changes Made:** 
- Replaced the bare `except:` with specific `FileNotFoundError` and `json.JSONDecodeError` handlers
- Added validation that every card has non-empty `front` and `back` strings
- Added the card's position to the error message so the user can find the bad entry

**Reasoning:** 
- A bare `except:` hides real bugs, including `KeyboardInterrupt`
- A card without a `back` would break the quiz loop later, far from the cause
- A message that names the bad card is far easier to act on

**Outcome:** The loader now rejects bad decks with one readable line, and `test_load_missing_required_field` passes.

**Lessons Learned:** 
- AI covered the happy path well but under-specified the error handling
- Naming the exact failure cases in the prompt produced better code than asking for "error handling"
- Each requirement in the prompt should map to a test

---

## Your Log Entries

### 2026-11-28 - JSON Loader with Dual Format Support

**Context:** The project requires loading flashcards from two JSON formats: a simple array and an object with a "cards" wrapper. I needed a robust loader that validates both formats and provides clear error messages.

**AI Tool Used:** Claude Haiku 4.5

**Prompt/Request:** "Create utils/loader.py with a load_cards() function that loads flashcards from JSON files. Support both formats: array [{"front": "...", "back": "..."}] and object {"cards": [...]}. Return a TypedDict list of Card objects. Raise FileNotFoundError, json.JSONDecodeError, or ValueError for bad data. Use type hints and validate that each card has 'front' and 'back' fields."

**AI Response:** Claude generated a clean load_cards() function using Path for file handling, json.load() for parsing, and proper type hints with TypedDict. It correctly handled both formats with isinstance checks and raised appropriate exceptions. The implementation was well-structured and production-ready.

**Changes Made:** 
- Added explicit validation loop to ensure each card is a dict with both required fields
- Wrapped validation logic in a more defensive check before processing
- Added str() conversion to handle non-string field values
- Improved error message clarity by specifying "must have 'front' and 'back' fields"

**Reasoning:** 
- Type validation protects against invalid data earlier in the pipeline
- Converting to strings ensures consistent behavior with user input
- Clear error messages reduce debugging time for end users
- Defensive checks prevent silent failures downstream

**Outcome:** The loader now passes all 8 test cases including edge cases like missing files, invalid JSON, missing fields, and type conversion. It's used successfully by all quiz modes.

**Lessons Learned:** 
- AI generated good structure but missed defensive validation
- Specifying "validate required fields" in the prompt would have been clearer
- Testing edge cases revealed areas where additional validation helped
- Type hints caught issues that would otherwise be silent failures

---

### 2026-11-28 - Quiz Mode Architecture with Strategy Pattern

**Context:** I needed three distinct ways to quiz the user (sequential, random, adaptive) that share common logic like asking questions and tracking scores. The ideal approach is the Strategy Pattern with a base class and factory function.

**AI Tool Used:** Claude Haiku 4.5

**Prompt/Request:** "Create utils/quiz.py with a QuizMode abstract base class containing ask_question() and print_stats() methods. Create three concrete classes: SequentialQuiz, RandomQuiz, and AdaptiveQuiz. Each should inherit from QuizMode and implement run(). Add a create_quiz(mode, cards) factory function. Use type hints and Dict/List from typing."

**AI Response:** Claude created a well-structured base class with the common interface, three concrete implementations, and a factory function. The ask_question() method handled user input, answer validation, and scoring. The factory used simple if-elif logic.

**Changes Made:** 
- Fixed ask_question() return type to Optional[bool] to handle quit scenario
- Completely rewrote AdaptiveQuiz algorithm after initial version caused infinite loops
- Simplified adaptive algorithm to use a "mastered" set instead of deck modification
- Added max_rounds safeguard to prevent potential infinite loops
- Added type annotation for mastered: set[int]

**Reasoning:** 
- Original adaptive quiz had a bug where it looped indefinitely on wrong answers
- Modifying a list while iterating is error-prone; using a set is cleaner
- Performance tracking needed bounds to handle edge cases
- Optional[bool] correctly represents the None case when user quits
- Type annotations catch issues early with mypy

**Outcome:** All three quiz modes work correctly. Sequential and Random modes are straightforward; Adaptive focuses on difficult cards using performance scoring. Factory pattern allows easy mode selection.

**Lessons Learned:** 
- AI's initial implementation looked good but had subtle bugs in complex logic
- Iterating with mutable state is risky; prefer immutable tracking
- Testing edge cases (wrong answers, quit) revealed type issues
- Performance algorithms need safeguards against infinite loops
- Mocking in tests needs sufficient input values to avoid StopIteration errors

---

### 2026-11-28 - CLI Entry Point with Click Framework

**Context:** The application needs a command-line interface with help text, mode selection, and file path arguments. I chose Click as it's cleaner than argparse and provides built-in validation.

**AI Tool Used:** Claude Haiku 4.5

**Prompt/Request:** "Create main.py as the CLI entry point using Click. Add @click.command() with --mode (-m) option supporting 'sequential', 'random', 'adaptive' (default sequential), and --file (-f) option with default 'data/glossary.json'. Load cards with load_cards(), create quiz with create_quiz(), call quiz.run(). Handle FileNotFoundError and ValueError with sys.exit(1)."

**AI Response:** Claude generated a complete Click-based CLI with proper decorators, type hints, and error handling. The main() function correctly imported and called the loader and quiz factory.

**Changes Made:** 
- Removed unused pathlib.Path import
- Split long line in @click.option to meet flake8's 79-character limit
- Added type checking for empty card list before creating quiz
- Improved error messages with context about what failed

**Reasoning:** 
- Unused imports violate flake8 and confuse readers
- Long lines reduced readability; splitting improves maintainability
- Empty card lists would create silent failures; fail fast with clear message
- Specific error messages help users debug configuration issues

**Outcome:** main.py provides a clean CLI interface with proper help text, error handling, and integration with the loader and quiz system. All arguments work as specified.

**Lessons Learned:** 
- Click provided better UX than argparse with less boilerplate
- Type hints in Click decorators catch issues early
- Defensive checks (empty list) prevent confusing downstream errors
- Flake8 enforces style that improves readability
- Error handling at boundaries (file I/O) is critical for robustness

---

### 2026-11-28 - Comprehensive Test Suite with Mocking

**Context:** Quality requires 26+ test cases covering loader, quiz modes, and integration. Tests must use mocking to simulate user input without actual I/O, and achieve >80% code coverage.

**AI Tool Used:** Claude Haiku 4.5

**Prompt/Request:** "Create tests/test_loader.py with 8 tests covering array format, object format, missing files, invalid JSON, missing fields, type conversion, and empty arrays. Create tests/test_quiz.py with 18 tests covering each quiz mode, quit functionality, case-insensitivity, and stats printing. Use pytest, patch('builtins.input'), and fixtures for sample_cards. Aim for >80% coverage."

**AI Response:** Claude generated comprehensive test files with proper structure. Used pytest fixtures for sample data, mock.patch for input simulation, and asserts for behavior verification. Tests were well-organized into classes by feature.

**Changes Made:** 
- Fixed test assertions to match actual error messages
- Increased input values in adaptive quiz tests after discovering they asked more questions than provided
- Added proper handling for case-insensitive answer checking
- Removed unused Mock imports (MagicMock, Card type in tests)
- Fixed long method signatures by breaking into multiple lines

**Reasoning:** 
- Test assertions must match actual error messages; exact matches catch implementation drift
- Adaptive quiz's multiple rounds required more mock inputs than initially expected
- Unused imports violate flake8; Mock should only be used if actually called
- Long lines reduce readability; wrapping improves maintainability
- Black formatting sometimes conflicts with flake8's line length; configure flake8 max-line-length=88

**Outcome:** 26 tests passing with 91% code coverage. Tests validate both happy path and error cases. Mocking provides reproducible test behavior without file I/O side effects.

**Lessons Learned:** 
- AI generated test structure well but test data values needed adjustment
- Mock inputs must cover all loop iterations; insufficient inputs cause StopIteration
- Testing edge cases (quit, wrong answers) is as important as happy path
- Black and flake8 have different line length defaults; configuration resolves conflicts
- Comprehensive tests catch bugs early; they're worth the development time

---

### 2026-11-28 - Code Quality Automation and Configuration

**Context:** The project requires all code to pass pytest, black, flake8, and mypy. Initial code had formatting and linting issues that required configuration and fixes.

**AI Tool Used:** Claude Haiku 4.5

**Prompt/Request:** "Ensure all code passes pytest (>80% coverage), black (formatting), flake8 (linting with no errors), and mypy (type checking). Fix any issues. Add a setup.cfg file to configure flake8 max-line-length=88 to match black's default. Update all imports to remove unused ones."

**AI Response:** Claude ran all quality checks, identified specific violations (unused imports, long lines, missing type annotations), and provided targeted fixes. It configured setup.cfg to align black and flake8 settings.

**Changes Made:** 
- Created setup.cfg with flake8 max-line-length=88 and extend-ignore E203, W503
- Removed unused imports: pathlib.Path, Card (in tests), MagicMock, Tuple
- Fixed return type of ask_question() to Optional[bool] for quit case
- Added type annotation mastered: set[int] in AdaptiveQuiz
- Reformatted code with black multiple times as manual edits sometimes created new issues
- Split long lines in function definitions and decorators

**Reasoning:** 
- Configuration files ensure tools work together; different defaults cause conflicts
- Unused imports add noise and confuse readers about dependencies
- Type hints catch bugs early; mypy requires complete annotations
- Black and manual line-breaking don't always agree; rerunning black after edits is essential
- extend-ignore E203, W503 matches Black's style conventions

**Outcome:** All 26 tests pass, 91% coverage, black/flake8/mypy all report success. Code is clean, type-safe, and maintainable.

**Lessons Learned:** 
- Quality tool conflicts are common; setup.cfg resolves them quickly
- Iterative formatting (manual edit → black run → check again) is necessary
- Type annotations add development time but catch real bugs
- Running all checks at once reveals dependencies: type issues prevent flake8 success
- Quality tools are not obstacles; they're guardrails that improve code 

---

## Tips for Effective AI Collaboration

### 1. Be Specific in Your Requests
- ❌ "Write a function"
- ✅ "Write a function that validates email addresses using regex, returns a boolean, and includes proper error handling"

### 2. Provide Context
- Include relevant code snippets
- Explain the larger goal
- Mention any constraints or requirements

### 3. Review and Understand
- Never copy AI code without understanding it
- Ask for explanations of complex logic
- Test the code before accepting it

### 4. Iterate and Refine
- Use follow-up questions to improve the code
- Ask for alternative implementations
- Request code reviews and suggestions

### 5. Document Your Process
- Keep detailed notes in this log
- Explain your decision-making process
- Track what works and what doesn't

## Common AI Collaboration Patterns

### Code Generation
- Initial implementation of classes/functions
- Boilerplate code creation
- Test case generation

### Code Review
- Ask AI to review your code for issues
- Request suggestions for improvements
- Get feedback on code structure

### Problem Solving
- Debugging help
- Algorithm suggestions
- Architecture advice

### Learning and Explanation
- Ask for explanations of complex concepts
- Request examples of design patterns
- Get guidance on best practices

## Reflection Questions

As you work through the project, consider these questions:

1. **What types of tasks did AI help with most effectively?**
2. **Where did you need to make the most modifications to AI suggestions?**
3. **What patterns did you notice in AI strengths and weaknesses?**
4. **How did your prompting technique improve over time?**
5. **What would you do differently in future AI collaborations?**

## Summary Statistics

At the end of your project, fill out these statistics:

- **Total AI interactions:** ___
- **Lines of AI-generated code used:** ___
- **Lines of AI-generated code modified:** ___
- **Most helpful AI interaction:** ___
- **Most challenging AI interaction:** ___
- **Biggest lesson learned:** ___

---

**Note:** This log is a required component of your final project report. Be thorough and honest in your documentation to demonstrate your learning process and AI collaboration skills.