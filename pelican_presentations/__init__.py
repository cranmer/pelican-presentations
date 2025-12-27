"""
Pelican Presentations Plugin
============================

A Pelican plugin that generates a presentations page from YAML data,
compatible with the IRIS-HEP presentations format.

Usage:
    Add to pelicanconf.py:
        PRESENTATIONS_SRC = 'content/presentations.yml'

    The plugin will make 'presentations' available in your templates
    and can generate a presentations.html page via DIRECT_TEMPLATES.
"""

import logging
from datetime import datetime, date
from pathlib import Path

import yaml
from pelican import signals

__version__ = '0.1.0'

logger = logging.getLogger(__name__)


def parse_date(date_value):
    """Parse date from various formats."""
    if isinstance(date_value, datetime):
        return date_value
    # Handle date objects (PyYAML parses YYYY-MM-DD as date, not datetime)
    if isinstance(date_value, date):
        return datetime.combine(date_value, datetime.min.time())
    if isinstance(date_value, str):
        # Try common formats
        for fmt in ['%Y-%m-%d', '%Y/%m/%d', '%d-%m-%Y', '%B %d, %Y']:
            try:
                return datetime.strptime(date_value, fmt)
            except ValueError:
                continue
    return None


def format_date(date_obj):
    """Format date as 'DD Mon YYYY' (e.g., '25 Jul 2025')."""
    if date_obj:
        return date_obj.strftime('%d %b %Y')
    return ''


def load_presentations(source_path):
    """
    Load presentations from a YAML file.

    Supports both iris-hep format (with 'presentations' key) and
    a simple list format.
    """
    presentations = []

    try:
        with open(source_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        logger.warning(f'Presentations file not found: {source_path}')
        return presentations
    except yaml.YAMLError as e:
        logger.warning(f'Error parsing presentations YAML: {e}')
        return presentations

    if data is None:
        return presentations

    # Handle iris-hep format (nested under 'presentations' key)
    if isinstance(data, dict) and 'presentations' in data:
        raw_presentations = data['presentations'] or []
    elif isinstance(data, list):
        raw_presentations = data
    else:
        logger.warning('Presentations data should be a list or contain a "presentations" key')
        return presentations

    for item in raw_presentations:
        if not isinstance(item, dict):
            continue

        # Parse and validate the presentation
        date_obj = parse_date(item.get('date'))

        presentation = {
            'title': item.get('title', 'Untitled'),
            'date': date_obj,
            'date_formatted': format_date(date_obj),
            'url': item.get('url', ''),
            'meeting': item.get('meeting', ''),
            'meetingurl': item.get('meetingurl', ''),
            'location': item.get('location', ''),
            'video': item.get('video', ''),
            'focus_area': item.get('focus-area', ''),
            'project': item.get('project', ''),
            # Additional fields for flexibility
            'event': item.get('event', item.get('meeting', '')),
            'eventurl': item.get('eventurl', item.get('meetingurl', '')),
        }

        presentations.append(presentation)

    # Sort by date, most recent first
    presentations.sort(key=lambda x: x['date'] or datetime.min, reverse=True)

    return presentations


def group_presentations_by_year(presentations):
    """Group presentations by year for display."""
    by_year = {}
    for p in presentations:
        if p['date']:
            year = p['date'].year
        else:
            year = 'Unknown'

        if year not in by_year:
            by_year[year] = []
        by_year[year].append(p)

    # Return as sorted list of tuples (year, presentations)
    return sorted(by_year.items(), key=lambda x: (x[0] if isinstance(x[0], int) else 0), reverse=True)


def add_presentations(generator):
    """
    Add presentations data to the generator context.

    Configuration:
        generator.settings['PRESENTATIONS_SRC']: Path to YAML file
        generator.settings['PRESENTATIONS_YAML_FILES']: List of YAML files (alternative)

    Output:
        generator.context['presentations']: List of presentation dicts
        generator.context['presentations_by_year']: Presentations grouped by year
    """
    # Check for single file source
    source_file = generator.settings.get('PRESENTATIONS_SRC')

    # Check for multiple files
    source_files = generator.settings.get('PRESENTATIONS_YAML_FILES', [])

    all_presentations = []

    if source_file:
        all_presentations.extend(load_presentations(source_file))

    for src in source_files:
        all_presentations.extend(load_presentations(src))

    if not all_presentations:
        logger.info('No presentations loaded. Set PRESENTATIONS_SRC or PRESENTATIONS_YAML_FILES in config.')
        generator.context['presentations'] = []
        generator.context['presentations_by_year'] = []
        return

    # Re-sort combined list
    all_presentations.sort(key=lambda x: x['date'] or datetime.min, reverse=True)

    generator.context['presentations'] = all_presentations
    generator.context['presentations_by_year'] = group_presentations_by_year(all_presentations)

    logger.info(f'Loaded {len(all_presentations)} presentations')


def register():
    """Register the plugin with Pelican."""
    signals.generator_init.connect(add_presentations)
