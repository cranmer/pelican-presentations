# Pelican Presentations Plugin

A Pelican plugin to display presentations from YAML data, compatible with the [IRIS-HEP presentations format](https://iris-hep.org/docs/add_presentation).

## Features

- Load presentations from YAML files
- Compatible with IRIS-HEP YAML format
- Sort presentations by date (most recent first)
- Group presentations by year
- Provides template variables for custom display

## Installation

```bash
pip install pelican-presentations
```

Or install from source:

```bash
pip install git+https://github.com/cranmer/pelican-presentations.git
```

## Configuration

Add to your `pelicanconf.py`:

```python
# Single YAML file
PRESENTATIONS_SRC = 'content/presentations.yml'

# Or multiple YAML files
PRESENTATIONS_YAML_FILES = [
    'content/presentations.yml',
    'content/talks.yml',
]

# Add to direct templates to generate presentations.html
DIRECT_TEMPLATES = ['index', 'categories', 'authors', 'archives', 'presentations']
```

## YAML Format

The plugin supports the IRIS-HEP presentations format:

```yaml
presentations:
  - title: "My Talk Title"
    date: 2024-03-15
    url: https://slides.example.com/my-talk.pdf
    meeting: "Conference Name 2024"
    meetingurl: https://conference.example.com
    location: "Geneva, Switzerland"
    focus-area: as  # optional
    project: myproject  # optional

  - title: "Another Talk"
    date: 2024-01-20
    url: https://slides.example.com/another.pdf
    meeting: "Workshop on Things"
    meetingurl: https://workshop.example.com
    location: Virtual
```

### Required Fields

| Field | Description |
|-------|-------------|
| `title` | Talk title (use quotes if containing colons) |
| `date` | Date in YYYY-MM-DD format |

### Optional Fields

| Field | Description |
|-------|-------------|
| `url` | Link to presentation slides/materials |
| `meeting` | Meeting/conference name |
| `meetingurl` | URL to meeting/conference page |
| `location` | Physical location or "Virtual" |
| `focus-area` | Focus area code (for IRIS-HEP compatibility) |
| `project` | Associated project name |

## Template Usage

The plugin provides these variables in your templates:

### `presentations`

A list of presentation dictionaries, sorted by date (most recent first):

```jinja2
{% for p in presentations %}
<div class="presentation">
    <span class="date">{{ p.date_formatted }}</span>
    {% if p.url %}
    <a href="{{ p.url }}">{{ p.title }}</a>
    {% else %}
    {{ p.title }}
    {% endif %}
    {% if p.meeting %}
    at <a href="{{ p.meetingurl }}">{{ p.meeting }}</a>
    {% endif %}
    {% if p.location %}
    ({{ p.location }})
    {% endif %}
</div>
{% endfor %}
```

### `presentations_by_year`

Presentations grouped by year as a list of `(year, presentations)` tuples:

```jinja2
{% for year, talks in presentations_by_year %}
<h2>{{ year }}</h2>
<ul>
{% for p in talks %}
    <li>
        {{ p.date_formatted }} -
        {% if p.url %}<a href="{{ p.url }}">{{ p.title }}</a>{% else %}{{ p.title }}{% endif %}
    </li>
{% endfor %}
</ul>
{% endfor %}
```

## Example Template

Create `templates/presentations.html` in your theme:

```jinja2
{% extends "base.html" %}
{% block title %}Presentations{% endblock %}
{% block content %}
<section id="content" class="body">
    <h1 class="entry-title">Presentations</h1>

    {% for year, talks in presentations_by_year %}
    <h2>{{ year }}</h2>
    <ul class="presentations-list">
    {% for p in talks %}
        <li>
            <span class="date">{{ p.date_formatted }}</span> -
            {% if p.url %}
            <a href="{{ p.url }}">"{{ p.title }}"</a>
            {% else %}
            "{{ p.title }}"
            {% endif %}
            {% if p.meeting %}
            at {% if p.meetingurl %}<a href="{{ p.meetingurl }}">{{ p.meeting }}</a>{% else %}{{ p.meeting }}{% endif %}
            {% endif %}
            {% if p.location %}
            <span class="location">({{ p.location }})</span>
            {% endif %}
        </li>
    {% endfor %}
    </ul>
    {% endfor %}
</section>
{% endblock %}
```

## Using with IRIS-HEP Data

You can use the same YAML file for both your Pelican site and IRIS-HEP. Just copy or symlink your profile YAML from `_data/people/yourname.yml`:

```bash
# Copy your IRIS-HEP profile
cp ~/iris-hep.github.io/_data/people/cranmer.yml content/presentations.yml
```

The plugin will extract the `presentations` section automatically.

## License

MIT License - see [LICENSE](LICENSE) for details.
