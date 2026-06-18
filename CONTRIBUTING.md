<![CDATA[# 🤝 Contributing to Linked List Undo/Redo

First off, **thank you** for considering a contribution! Every bug report, feature
request, documentation improvement, and code patch helps make this project better for
everyone.

---

## Table of Contents

- [Code of Conduct](#-code-of-conduct)
- [How Can I Contribute?](#-how-can-i-contribute)
- [Reporting Bugs](#-reporting-bugs)
- [Suggesting Enhancements](#-suggesting-enhancements)
- [Your First Code Contribution](#-your-first-code-contribution)
- [Pull Request Process](#-pull-request-process)
- [Style Guidelines](#-style-guidelines)
- [License](#-license)

---

## 📜 Code of Conduct

This project follows the [Contributor Covenant](https://www.contributor-covenant.org/)
Code of Conduct. By participating, you agree to uphold a welcoming, inclusive, and
harassment-free environment.

**In short:** Be kind. Be respectful. Assume good intent.

---

## 💡 How Can I Contribute?

| Contribution Type | Description |
|---|---|
| 🐛 **Bug Reports** | Found something broken? Open an issue. |
| ✨ **Feature Requests** | Have an idea? Open an issue and tag it `enhancement`. |
| 📝 **Documentation** | Typos, unclear explanations, new examples — all welcome. |
| 🧪 **Tests** | More test coverage is always appreciated. |
| 💻 **Code** | New implementations, optimisations, or refactors. |
| 🌍 **Translations** | Help make the docs accessible in more languages. |

---

## 🐛 Reporting Bugs

Before reporting, please:

1. **Search existing issues** to avoid duplicates.
2. **Use the latest version** of the code.

When filing a bug report, include:

- **Environment:** OS, language version (Python 3.x, Node.js 18.x, GCC version).
- **Steps to reproduce:** Minimal, complete, and verifiable.
- **Expected behaviour:** What you expected to happen.
- **Actual behaviour:** What actually happened.
- **Error output:** Full stack traces or error messages.

---

## ✨ Suggesting Enhancements

Open an issue with the `enhancement` label and describe:

- **The problem** your enhancement would solve.
- **The proposed solution** (if you have one).
- **Alternatives considered** and why they were discarded.

---

## 🚀 Your First Code Contribution

Not sure where to start? Look for issues tagged:

- `good first issue` — Small, well-scoped tasks ideal for newcomers.
- `help wanted` — Issues where maintainers would appreciate community help.

### Setting Up the Development Environment

```bash
# Clone the repository
git clone https://github.com/<your-fork>/linked-list-undo-redo.git
cd linked-list-undo-redo

# Python
cd python/
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # if applicable

# JavaScript
cd javascript/
npm install

# C
cd c/
make
```

---

## 🔄 Pull Request Process

1. **Fork** the repository and create a branch from `main`:
   ```bash
   git checkout -b feature/my-new-feature
   ```

2. **Make your changes.** Follow the [style guidelines](#-style-guidelines).

3. **Add or update tests** for your changes.

4. **Run the full test suite** and make sure everything passes:
   ```bash
   # Python
   python -m unittest discover -s python/ -v

   # JavaScript
   cd javascript/ && npx jest

   # C
   cd c/ && make test
   ```

5. **Commit** with a clear, descriptive message:
   ```bash
   git commit -m "feat: add history size limiting to Python implementation"
   ```

   We loosely follow [Conventional Commits](https://www.conventionalcommits.org/):
   - `feat:` — A new feature
   - `fix:` — A bug fix
   - `docs:` — Documentation only changes
   - `test:` — Adding or updating tests
   - `refactor:` — Code change that neither fixes a bug nor adds a feature

6. **Push** and open a Pull Request against `main`.

7. **Respond to review feedback** promptly.

### PR Checklist

- [ ] Code compiles / runs without errors
- [ ] All existing tests pass
- [ ] New tests added for new functionality
- [ ] Documentation updated if applicable
- [ ] Commit messages follow Conventional Commits

---

## 🎨 Style Guidelines

### Python

- Follow [PEP 8](https://peps.python.org/pep-0008/).
- Use **type hints** for all function signatures.
- Use `"""docstrings"""` for all public classes and methods.
- Maximum line length: **88 characters** (Black formatter default).

### JavaScript

- Use **ES6+** features (classes, `const`/`let`, arrow functions).
- Follow the [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript).
- Use `/** JSDoc */` comments for public APIs.

### C

- Follow **C11** standard.
- Use `snake_case` for functions and variables.
- Use `UPPER_CASE` for macros and constants.
- Free all allocated memory — run with `valgrind` if possible.
- Comment all public functions in the header file.

### Documentation (Markdown)

- Use **ATX-style headers** (`#`, `##`, `###`).
- One sentence per line (for cleaner diffs).
- Use fenced code blocks with language identifiers.
- Diagrams: prefer Mermaid over external images.

---

## 📄 License

By contributing, you agree that your contributions will be licensed under the
[MIT License](LICENSE) that covers this project.

---

Thank you for helping make this project better! 🎉
]]>
