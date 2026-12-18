"""Alternate pen paths for Latin text, numerals and delimiters in the study guide."""
from collections import Counter
from functools import lru_cache
import math
from random import Random
from string import ascii_letters, digits

import hands
import ink
from stroke_data import profile


def paths(*variants):
    """Each variant is one or more strokes in a normalized ten-unit box."""
    return tuple(
        tuple(tuple(tuple(float(v) / 10 for v in point.split(','))
                    for point in stroke.split()) for stroke in variant.split('/'))
        for variant in variants
    )


DIGITS = {
    '0': paths('5,.3 2,-.2,.3,1.9,.4,5.4 .5,8.8,2.4,10,5,9.8 8.2,9.7,9.6,7.3,9.5,4.8 9.3,1.8,7.8,.3,5,.3'),
    '1': paths('1.5,3.1 5.9,.4 5.3,4.1,5.3,8,5.5,9.9',
               '1.7,2.7 5.7,.5 5.3,3.4,5.8,7.2,5.8,9.8'),
    '2': paths('1,2.1 1.9,-.1,7.8,-.6,8.7,1.9 9.6,4.2,5,6.6,1,9.4 3.5,9.3,6.5,9.5,9.7,9.4',
               '1.1,2.5 2.4,0,8.5,-.2,9,2.3 9.5,4.3,5.6,6.3,1.1,9.6 3.9,9.6 9.4,9.6'),
    '3': paths('1.2,1.2 3.5,-.4,8.2,0,8.6,2.1 8.9,3.6,7,4.8,4,4.8 7.7,4.6,9.4,5.9,9,7.8 8.5,10.3,3,10.4,1,8.7',
               '1.4,.9 4.2,-.4,8.7,.3,8.8,2.3 8.8,3.7,6.7,4.5,4,4.7 7.7,4.9,9.3,6,8.9,7.9 8.3,10.1,4,10.2,1.1,9'),
    '4': paths('5.4,.5 1,6.4 9.7,6.4/7.4,2.1 7.4,9.9',
               '6.2,.3 1.1,6 9.4,6.1/7.3,1.8 7.3,10'),
    '5': paths('9.4,.5 2,.5 1.4,4.8 4.1,3.7,8.7,4.1,9,6.6 9.4,9.5,4.8,11,1.2,8.8',
               '9.1,.6 2.2,.7 1.8,4.8 4.4,3.7,8.5,4.2,9.1,6.5 9.7,9.4,4.9,10.9,1.2,8.9'),
    '6': paths('8.3,.6 4.2,.3,1.1,2.9,1.1,6.2 1,9,3.2,10.1,5.6,9.7 8,9.4,9.9,7.9,9,6.1 7.9,3.9,3.6,4.1,1.4,6.4',
               '8.1,.6 4.4,.7,1.3,3.3,1.2,6.5 1,9.1,3.4,10.1,5.9,9.6 8.7,9.2,9.7,7.1,8.4,5.6 7.2,4.1,3.7,4.2,1.4,6.5'),
    '7': paths('.8,.7 9.4,.6 7.1,3.3,5,6.5,3.8,9.8',
               '1,.5 9.2,.6 7,3.5,4.8,6.8,3.4,9.8'),
    '8': paths('5,.4 8.3,.3,9.5,2.4,7.9,3.9 6.2,5.3,1,5.9,1,7.8 .9,10.6,8.9,10.7,9.1,7.6 9.2,5.7,5.5,4.9,3.5,4 1,2.8,1.9,.5,5,.4'),
    '9': paths('8.8,3.9 7.2,6.3,1,6.1,1,3.5 .8,-.4,8.9,-.8,9,3.3 9.3,5.9,7.5,8.8,3,9.7',
               '8.7,4.2 6.5,6.1,1,6.1,1,3.4 1,-.1,8.6,-.4,9,3.3 9.3,5.5,7.5,8.2,3.8,9.7'),
}

# Distinct structures and proportions for the most frequently repeated variables.
# Keep capitals and lowercase distinct, especially in subscripts.
LETTERS = {
    'S': paths(
        '9.3,1.2 7.6,-.4,1.1,.2,1.3,2.8 1.5,4.9,8.7,4.5,8.9,7.1 9.3,9.4,3.5,11,.9,8.9',
        '8.2,.6 5.2,-.1,1.4,1.3,2.1,3.4 2.8,5.2,8.5,5.5,8.2,7.6 7.9,9.6,3.8,10.4,1.6,9.5',
        '9.4,1.4 7.3,.1,2.2,-.4,1.2,1.7 .1,4.2,7.1,4.8,8.7,6.5 10.5,9.1,4.8,10.7,.7,9.1'),
    'T': paths('.3,.8 9.9,.8/5.1,.7 4.8,9.8',
               '.3,1.2 3.4,.2,6.5,.1,9.9,.3/5.6,.75 5,3.4,4.8,7.2,4.4,9.8'),
    'K': paths('1,.3 1,9.7/9.3,.6 1.5,5.3 9.5,9.8',
               '1.5,.2 1.1,4.2,1.3,7.1,.8,9.8/9.3,.9 7.5,2.5,5.2,4.4,1.6,6 4,5.7,6.5,8,9.5,9.6'),
    'F': paths('1,.6 1,9.9/1,.6 9.7,.5/1,4.9 7.8,4.9',
               '9.7,.55 6.7,.1 1.2,.8 .8,9.8/1.1,5.3 4.3,4.6,6.3,4.7,8.4,4.7'),
    'N': paths('1,9.8 1,.5 9,9.7 9,.45',
               '1,9.8 1.9,.4 4.2,2.3,7.1,8.3,8.6,9.5 9.2,6.4,8.9,2.2,9.4,.35'),
    'V': paths('.4,.5 4.9,9.8 9.7,.3',
               '.5,.35 2.4,2.8,3,7.9,4.4,9.8 6.1,7.9,8.4,3.4,9.8,.4'),
    'C': paths('9.1,1.6 7.6,-.4,1.5,.2,1,4.8 .5,8.8,4.9,11,9.1,8.5',
               '9.3,.95 7.2,-.1,3.8,.1,2,2.8 .1,5.2,1.2,8.8,4.8,9.6 6.5,10,8,9.6,9.4,8.7'),
    'I': paths('1.2,.7 8.8,.7/5,.7 5,9.5/1.2,9.5 8.9,9.5',
               '1.5,.7 8.6,.4/5.4,.65 5.1,4.1,4.8,7.2,4.8,9.4/1.3,9.7 8.7,9.2'),
    'l': paths('4.6,.25 4.1,4.6,4.1,7.8,4.7,9.8',
               '4.8,.25 4.4,4.6,4.3,7.4,4.45,8.8 4.6,9.5,5.3,9.7,6.7,9.7'),
    'q': paths('8.1,1.9 5.7,-.15,1.1,.45,1.1,3.1 1.1,6.5,6.1,6.6,8.1,3.3/8.1,.8 7.8,4.2,8,7.6,8.1,9.9',
               '8,2 6.4,.35,2,.45,1.5,3.1 1,5.9,5.7,7,8.1,3.7/8.45,.75 8,4.2,7.85,7.5,8.15,9.9'),
    'y': paths('1.0,.6 1.2,3.9,2.5,6.2,4.9,5.9 6.9,5.7,8.6,3.45,8.6,.7 8.5,4.9,6.9,9.2,2.25,9.8',
               '1,.9 3.15,4.55 4.85,5.95/9.15,.65 6.4,4.35,5.9,7.95,2.3,9.7'),
    'r': paths('1.5,9.8 1.5,1/1.6,4.2 3,1.7,5.5,-.1,9.5,1.2',
               '2,1 2,9.6 1.6,4,5,0,9.1,1'),
    'x': paths('.8,.6 9.2,9.6/9.4,.6 .6,9.6',
               '1,.4 3,1.9,6,8.4,9,9.6/9.3,.5 6.7,3.5,3.5,7.7,.55,9.6'),
}

# The right hand forms are reflections with a separate choice of curve.
ROUND = paths(
    '9.4,.25 -.25,2.15,-.1,7.95,9.5,9.85',
    '8.6,.1 4.9,1.15,3.55,3.25,3.6,5.05 3.65,7.15,5.15,9.15,9.4,9.8',
    '9.5,.35 5,1.85,2.2,3.05,2.35,5 2.5,7.6,5.85,9.5,9.35,9.75',
)
SQUARE = paths('9.5,.35 2,.35 2,9.65 9.5,9.65',
               '9.35,.25 2.45,.5 2,9.55 9.6,9.55')
BRACES = paths(
    '9.55,.25 5.1,.18,5.35,1.15,5.35,3.35 5.35,4.2,4.3,4.68,.55,4.94 '
    '4.1,5.13,5.4,5.8,5.4,6.55 5.4,8.68,5.2,9.74,9.55,9.78',
    '9.65,.42 6.9,.32,5.8,1.08,5.65,3.52 5.55,4.38,3.94,4.74,.95,5.02 '
    '3.8,5.19,5.5,5.71,5.6,6.58 5.84,9.08,6.85,9.53,9.75,9.72',
    '9.42,.18 4.48,.75,5.48,2.17,5.1,3.65 4.89,4.45,3.26,4.8,.35,4.98 '
    '3.45,5.26,4.8,5.42,5.12,6.4 5.49,7.65,4.63,9.38,9.52,9.9',
)
# Display braces span the same rows but differ in how their shoulders,
# waist and ends are drawn. Keep the right edge within the original slot.
DISPLAY_BRACES = paths(
    '9.85,.7 4.95,.32,3.65,1.02,3.82,2.46 '
    '4.0,3.83,4.05,4.57,.25,5.0 3.60,5.36,4.31,5.89,4.21,7.19 '
    '4.10,8.68,4.94,9.49,9.78,9.35',
    '8.0,.12 4.12,.84,5.55,2.24,4.97,3.69 '
    '4.53,4.56,2.05,4.61,.18,4.96 3.70,5.13,5.65,5.74,5.73,6.82 '
    '5.78,7.89,5.13,9.09,8.55,9.87',
    '9.85,.26 8.22,.28,6.72,.56,6.42,1.46 '
    '6.01,2.58,7.1,4.47,.16,5.04 4.00,5.13,4.31,5.81,4.33,7.08 '
    '4.31,8.84,5.01,9.78,7.35,9.81',
    '8.77,.15 4.02,.55,5.36,2.12,5.51,3.45 '
    '5.65,4.33,3.11,4.69,.48,5.0 3.23,5.44,6.25,5.65,6.21,6.73 '
    '5.99,8.03,6.19,9.02,9.83,9.86',
)
DISPLAY_BRACE_PROPORTIONS = ((1.09, 1.02), (.79, 1.04), (1.02, 1.00), (.70, .95))
ASCII_LEFT = {'(', '（', '[', '{', '｛'}
ASCII_RIGHT = {')', '）', ']', '}', '｝'}
BRACKETS = ASCII_LEFT | ASCII_RIGHT


def install(seed):
    """Install after the fusion renderer loads its other pen layers."""
    rng = Random(seed + 619)
    counts = Counter()
    order = {}
    data = (profile('neatest')['en'], profile('neat_slant')['en'])
    display_brace_steps = Counter()

    @lru_cache(None)
    def choices(char):
        if char in DIGITS:
            return DIGITS[char]
        if char in BRACKETS:
            if char in '[]':
                return SQUARE
            return BRACES if char in '{}｛｝' else ROUND
        variants = list(LETTERS.get(char, ()))
        if char not in LETTERS:
            # Both cohorts are curated Latin samples. Use upright samples for
            # the narrow ascenders whose larger loops resemble other glyphs.
            profiles = data[:1] if char in 'ijJQq' else data
            for cohort in profiles:
                for strokes in cohort[char][:2]:
                    cleaned = [hands.curve(s) for s in hands.normalized(strokes)]
                    variants.append(tuple(tuple(map(tuple, poly)) for poly in cleaned))
        return tuple(variants)

    def select(char, kind, variants):
        key = (char, kind)
        index = counts[key] % len(variants)
        if index == 0:
            cycle = list(range(len(variants)))
            rng.shuffle(cycle)
            if key in order and len(cycle) > 1 and cycle[0] == order[key][-1]:
                cycle[0], cycle[1] = cycle[1], cycle[0]
            order[key] = cycle
        counts[key] += 1
        return variants[order[key][index]]

    initial_draw = ink.draw

    def draw(x, y, w, h, char, bold, color, kind):
        if (kind not in ('m', 't') or len(char) != 1
                or char not in ascii_letters + digits and char not in BRACKETS):
            return initial_draw(x, y, w, h, char, bold, color, kind)
        if w <= 0 or h <= 0:
            return initial_draw(x, y, w, h, char, bold, color, kind)
        variants = choices(char)
        strokes = select(char, kind, variants)
        numeral = char in digits
        bracket = char in BRACKETS
        cap_height = numeral or bracket or char.isupper() or char in 'bdfghijklpqty'
        pen = h * (0.108 if cap_height else 0.161)
        pen = min(1.11, max(0.39, pen * (1.10 if bold else 1.0)))
        pen *= rng.uniform(0.94, 1.05)
        if char in '1ilIj':
            pen *= 0.92
        if bracket:
            pen = min(0.91, 0.25 + h * .044) * rng.uniform(.94, 1.05)
        width = max(w * .70, w - 0.47 * pen)
        height = max(h * .81, h - 0.43 * pen)
        xc = x + w / 2
        yc = y + h / 2
        if numeral:
            width *= 0.92
            if char in '17':
                width = min(width, .63 * h)
        lean = 0 if bracket else min(.13 * width, .47) * rng.uniform(-.25, 1.18)
        if char == 'S':
            form = next(i for i, variant in enumerate(variants) if variant is strokes)
            width *= (1.01, .88, 1.08)[form]
            lean = (.14, .02, .32)[form] * width
        if kind == 'm' and char in '{}｛｝' and h > 10:
            form = display_brace_steps[char] % len(DISPLAY_BRACES)
            display_brace_steps[char] += 1
            strokes = DISPLAY_BRACES[form]
            width_factor, height_factor = DISPLAY_BRACE_PROPORTIONS[form]
            width *= width_factor
            height *= height_factor
            # Preserve clearance on the opening side of the bracket.
            xc -= (-1 if char in ASCII_RIGHT else 1) * max(0, (width - w) / 2)
        if kind == 'm' and char in 'dF' and h < 6.7:
            xc += min(.14, .03 * w)
        if not bracket:
            yc += .06 * math.sin(x * .21 + y * .16)
        mirror = -1 if char in ASCII_RIGHT else 1

        def map_stroke(segment):
            coords = []
            for a, t in zip(segment[::2], segment[1::2]):
                coords.extend((
                    xc + mirror * (a - .5) * width - (t - .5) * lean,
                    yc + (t - .5) * height,
                ))
            return tuple(coords)

        for sequence in strokes:
            if len(sequence) == 1:
                a, t = sequence[0]
                sequence = (sequence[0], (a + .04, t))
            ink.stroke([map_stroke(seg) for seg in sequence], color, pen)

    ink.draw = draw
