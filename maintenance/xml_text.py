"""Locate XML attributes without reserializing game logic or formatting."""
import re
from xml.parsers import expat
from xml.sax.saxutils import escape

ATTR = re.compile(rb'([\w:.-]+)\s*=\s*("[^"]*"|\x27[^\x27]*\x27)')
VISIBLE = {
    'Message': ('text',), 'IfMessage': ('text',), 'Query': ('text', 'yes', 'no'),
    'ShowScene': ('text',), 'ShowTextOverlay': ('text',), 'AddQuest': ('description',),
    'Line': ('text',),
}

def attributes(raw, extra_visible=None):
    parser = expat.ParserCreate()
    stack, records = [], []
    def start(tag, attrs):
        if stack:
            counts = stack[-1]['counts']
            counts[tag] = counts.get(tag, 0) + 1
            path = stack[-1]['path'] + f'/{tag}[{counts[tag]}]'
        else:
            path = f'/{tag}[1]'
        offset = parser.CurrentByteIndex
        quote, end = None, offset
        while end < len(raw):
            value = raw[end]
            if quote is None and value in (34, 39):
                quote = value
            elif value == quote:
                quote = None
            elif quote is None and value == 62:
                break
            end += 1
        for match in ATTR.finditer(raw[offset:end]):
            key = match.group(1).decode('utf8')
            if key in VISIBLE.get(tag, ()) or key in (extra_visible or {}).get(tag, ()):
                value_start, value_end = match.span(2)
                records.append({'path': path, 'tag': tag, 'attribute': key, 'source': attrs[key],
                                'start': offset + value_start + 1, 'end': offset + value_end - 1,
                                'quote': chr(raw[offset + value_start]),
                                'ancestor_tags': [x['tag'] for x in stack]})
        stack.append({'tag': tag, 'path': path, 'counts': {}})
    parser.StartElementHandler = start
    parser.EndElementHandler = lambda tag: stack.pop()
    parser.Parse(raw, True)
    return records

def patch(raw, changes, extra_visible=None):
    records = {(r['path'], r['attribute']): r for r in attributes(raw, extra_visible)}
    replacements = []
    for change in changes:
        record = records[(change['source_locator']['xml_path'], change['source_locator']['attribute'])]
        if record['source'] != change['source']:
            raise ValueError(f'Source changed: {change["unit_id"]}')
        value = escape(change['translation']).replace('\r', '&#13;').replace('\n', '&#10;')
        value = value.replace('"', '&quot;') if record['quote'] == '"' else value.replace("'", '&apos;')
        replacements.append((record['start'], record['end'], value.encode('utf8')))
    out = raw
    for start, end, value in sorted(replacements, reverse=True):
        out = out[:start] + value + out[end:]
    # Reparse and prove that only explicitly targeted display attributes changed.
    original = {key: r['source'] for key, r in records.items()}
    actual = {(r['path'], r['attribute']): r['source'] for r in attributes(out, extra_visible)}
    expected = original.copy()
    for change in changes:
        expected[(change['source_locator']['xml_path'], change['source_locator']['attribute'])] = change['translation']
    if actual != expected:
        raise ValueError('Display attribute readback differs')
    return out
