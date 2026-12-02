#!/usr/bin/env python3
"""Two scoped Fourth Down UI fixes; run from the GitHub repository root.

Only edits index.html, script.js, and theme.css. Does not alter data,
visualization calculations, palettes, or the secondary explorer.
"""
from pathlib import Path
import argparse
import hashlib
import sys

EXPECTED_BLOBS = {
    "index.html": "a494c226e48ad552cda7e3ce6e059b9f6a1311e1",
    "script.js": "6076afdb0642645b2d2e9104b4a96b96df246041",
    "theme.css": "7540afae33ba469657d6fb2e69ae819e7fa2a967",
}

GUIDE = '''      <ol class="play-guide" aria-label="How to use the coaching challenge">
        <li><strong>1. Set the situation</strong><span>Adjust the field, yards to go, and quarter—or keep the default.</span></li>
        <li><strong>2. Make your call</strong><span>Choose go for it, punt, or field goal.</span></li>
        <li><strong>3. See the evidence</strong><span>Compare your choice with recorded NFL decisions below.</span></li>
      </ol>
'''

GUIDE_STYLES = '''
/* TA feedback: clear, numbered workflow; matches the existing pine-green theme. */
.play-guide {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  list-style: none;
  margin: 0 0 22px;
  padding: 17px 20px;
  background: #edf2eb;
  border: 1px solid var(--line);
  border-radius: 8px;
}
.play-guide li { display: flex; flex-direction: column; gap: 5px; min-width: 0; }
.play-guide li + li { border-left: 1px solid #c5d0c5; padding-left: 18px; }
.play-guide strong { color: var(--accent-deep); font-size: 18px; line-height: 1.3; }
.play-guide span { color: #34483d; font-size: 16px; line-height: 1.5; }
@media (max-width: 740px) {
  .play-guide { grid-template-columns: 1fr; gap: 12px; }
  .play-guide li + li { border-left: none; border-top: 1px solid #c5d0c5; padding: 12px 0 0; }
}
'''


def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected exactly 1 matching source snippet; found {count}. No files modified.")
    return text.replace(old, new, 1)


def patch_index(text):
    text = replace_once(
        text, '      <div class="challenge-grid">',
        GUIDE + '      <div class="challenge-grid">',
        'Add three-step guide')
    text = replace_once(text, '<span>CONFIGURE THE PLAY</span>',
                        '<span>STEP 1 · SET THE SITUATION</span>', 'Name step one')
    text = replace_once(text, '<p class="call-eyebrow">YOUR PLAYBOOK. YOUR CALL.</p>',
                        '<p class="call-eyebrow">STEP 2 · MAKE YOUR CALL</p>', 'Name step two')
    text = replace_once(text, 'PICK A PLAY TO REVEAL THE DATA ↓',
                        'STEP 2: CHOOSE A PLAY TO REVEAL THE DATA ↓', 'Clarify first action hint')
    return text


def patch_script(text):
    # Keep exactly the same heatmap cell sizes, data, positions, legend and behavior.
    # Increase top padding of the SVG by 40 px, moving cell row and footer down by 40.
    text = replace_once(text,
        'const width=1110,height=434, left=95,top=55,right=25,bottom=67;',
        'const width=1110,height=474, left=95,top=95,right=25,bottom=67;',
        'Heatmap header space')
    text = replace_once(text,
        "svg.append('text').attr('x',left).attr('y',20).attr('class','heat-axis-title').text('YARDS FROM OWN GOAL →');",
        "svg.append('text').attr('x',left).attr('y',29).attr('class','heat-axis-title').text('YARDS FROM OWN GOAL →');",
        'Move horizontal axis title')
    text = replace_once(text,
        "svg.append('text').attr('x',19).attr('y',32).attr('class','heat-axis-title').text('TO GO');",
        "const yAxisCenter = top + (height - top - bottom) / 2;\n"
        "    svg.append('text').attr('x',19).attr('y',yAxisCenter)\n"
        "      .attr('transform',`rotate(-90 19 ${yAxisCenter})`)\n"
        "      .attr('text-anchor','middle').attr('class','heat-axis-title').text('YARDS TO GO');",
        'Rotate left axis title into left margin')
    text = replace_once(text,
        "attr('y',43).attr('text-anchor','middle').attr('class','heat-tick').text(field.label)",
        "attr('y',top-23).attr('text-anchor','middle').attr('class','heat-tick').text(field.label)",
        'Move column tick labels under title')
    text = replace_once(text,
        "byId('choice-hint').textContent='PICK A PLAY TO REVEAL THE DATA ↓'",
        "byId('choice-hint').textContent='STEP 2: CHOOSE A PLAY TO REVEAL THE DATA ↓'",
        'Keep reset hint synchronized')
    return text


def patch_theme(text):
    if '/* TA feedback: clear, numbered workflow;' in text:
        raise ValueError('Guide styles are already present. No files modified.')
    return text.rstrip('\n') + '\n' + GUIDE_STYLES


def git_blob_sha(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path('.'), help='GitHub repository directory (default: current folder)')
    parser.add_argument('--check', action='store_true', help='Validate source and changes without writing files')
    args = parser.parse_args()
    repo = args.repo.expanduser().resolve()
    staged = {}
    try:
        for name, fn in [('index.html', patch_index), ('script.js', patch_script), ('theme.css', patch_theme)]:
            path = repo / name
            raw = path.read_bytes()
            sha = git_blob_sha(raw)
            if sha != EXPECTED_BLOBS[name]:
                raise ValueError(
                    f'{name} does not match the December 2 repository version '
                    f'(expected {EXPECTED_BLOBS[name][:12]}, got {sha[:12]}). '
                    'Please do not force this patch onto a changed file.')
            original = raw.decode('utf-8')
            edited = fn(original)
            if edited == original:
                raise ValueError(f'{name}: no modifications generated')
            staged[path] = edited
        # Finish all three files in memory before writing anything.
        if not args.check:
            for path, edited in staged.items():
                path.write_text(edited, encoding='utf-8')
    except (OSError, ValueError, UnicodeError) as exc:
        print('PATCH STOPPED: ' + str(exc), file=sys.stderr)
        return 1
    print(('CHECK PASSED; no files written' if args.check else 'PATCH APPLIED') + ':')
    for path in staged:
        print('  ' + path.name)
    print('Only the heatmap title layout and three-step guidance were changed.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
