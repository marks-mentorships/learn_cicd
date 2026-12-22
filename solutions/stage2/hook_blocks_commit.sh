set -e

pre-commit install

printf 'import os\n\n\ndef greet(name):\n    return f"xin chao {name}"\n' > stays/greet.py
git add stays/greet.py
if git commit -m "Add greeting"; then
    echo "the commit went through"
else
    echo "the hook stopped the commit"
    ruff check --fix stays/greet.py
    git add stays/greet.py
    git commit -m "Add greeting"
fi
