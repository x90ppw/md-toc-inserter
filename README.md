# md-toc-inserter

A tiny zero-dependency Python CLI that generates a table of contents for a
Markdown file and inserts it (or replaces the old one) between
`<!-- TOC -->` markers.

## Features

- GitHub-flavoured anchor slugs, including `-1`, `-2` suffixes for duplicate
  headings
- Headings inside fenced code blocks are ignored
- Repeatable: running it again replaces the previous TOC block in place
- Insert after the first H1, or at the top when there is no H1
- `--max-depth` and `--bullet` options

## Usage

```bash
# Print the TOC to stdout
python toc.py README.md

# Insert/replace the TOC inside the file
python toc.py README.md --in-place

# Write the TOC to a separate file
python toc.py notes.md -o toc.md

# Only include H1–H3, use * as the bullet
python toc.py notes.md --max-depth 3 --bullet "*"
```

## Example

Input:

```markdown
# My Project

## Getting Started
## Usage
### Basic
### Advanced
## License
```

Output TOC:

```markdown
- [My Project](#my-project)
  - [Getting Started](#getting-started)
  - [Usage](#usage)
    - [Basic](#basic)
    - [Advanced](#advanced)
  - [License](#license)
```

## Requirements

Python 3.8+ (standard library only, no installation needed).

## License

MIT
