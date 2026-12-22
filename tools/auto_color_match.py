"""
auto_color_match.py
-------------------
A Nuke module that builds a Group node. Connect the BG to input 1 and the FG to
input 2: the node matches the FG's brightness / saturation / hue to the BG and
composites it over the BG automatically (Merge over).

Install:
  1. Put this file in your ~/.nuke folder.
     (Windows: C:/Users/<your name>/.nuke , macOS/Linux: ~/.nuke)
  2. Add the two lines below to ~/.nuke/menu.py (create the file if it does not exist).

        import auto_color_match
        auto_color_match.register_menu()

  3. Restart Nuke. The menu MyTools > Auto Color Match (Ctrl+Alt+M) appears.

Usage:
  Connect BG to input 1 and FG to input 2, then press "Analyze (current frame)".
  Fine-tune with Amount / Mix and the Brightness / Saturation / Hue / Auto Merge switches.
"""

import nuke
import colorsys


# ---------- Analysis (called by the Analyze button) ----------
def _avg_rgb(node, use_alpha=False):
    w, h = node.width(), node.height()
    cx, cy = w / 2.0, h / 2.0
    vals = [nuke.sample(node, c, cx, cy, w, h) for c in ('red', 'green', 'blue')]
    if use_alpha:  # FG is premultiplied: divide by the alpha average to get the real color average
        a = nuke.sample(node, 'alpha', cx, cy, w, h)
        if a > 1e-4:
            vals = [v / a for v in vals]
    return vals


def _lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def _soft(ratio, power, lo, hi):
    # soften the ratio with a power (e.g. square root), then clamp to a range
    return max(lo, min(ratio ** power, hi))


def analyze_color_match(g):
    bg, fg = g.input(0), g.input(1)
    if bg is None or fg is None:
        nuke.message('Please connect both BG (input 1) and FG (input 2).')
        return
    bg_c = _avg_rgb(bg)
    fg_c = _avg_rgb(fg, use_alpha=True)

    # Brightness: apply only the square root of the ratio, limited to 0.6-1.6x
    gain = _soft(_lum(bg_c) / max(_lum(fg_c), 1e-5), 0.5, 0.6, 1.6)
    g['gain'].setValue(gain)

    bh, bs, bv = colorsys.rgb_to_hsv(*[max(0, min(c, 1)) for c in bg_c])
    fh, fs, fv = colorsys.rgb_to_hsv(*[max(0, min(c, 1)) for c in fg_c])

    # Saturation: apply only the square root of the ratio, limited to 0.6-1.5x
    g['sat_ratio'].setValue(_soft(bs / max(fs, 1e-4), 0.5, 0.6, 1.5))

    # Hue: trust the hue difference less when saturation is low, limited to +/-20 degrees
    dh = (bh - fh) * 360.0
    dh = (dh + 180) % 360 - 180
    dh *= min(bs, fs)
    g['hue_shift'].setValue(max(-20.0, min(dh, 20.0)))


# ---------- Node creation ----------
def create_auto_color_match():
    g = nuke.nodes.Group(name='AutoColorMatch')
    g.begin()

    bg = nuke.nodes.Input(name='BG')
    fg = nuke.nodes.Input(name='FG')

    grade = nuke.nodes.Grade(inputs=[fg])
    sat = nuke.nodes.Saturation(inputs=[grade])
    hsv = nuke.nodes.HSVTool(inputs=[sat])
    dis = nuke.nodes.Dissolve(inputs=[fg, hsv])  # overall Mix: 0 = original, 1 = corrected
    cp = nuke.nodes.Copy(inputs=[dis, fg], from0='rgba.alpha', to0='rgba.alpha')
    mrg = nuke.nodes.Merge2(inputs=[bg, cp], operation='over')
    sw = nuke.nodes.Switch(inputs=[cp, mrg])
    nuke.nodes.Output(inputs=[sw])

    # link to the user knobs
    for i in range(3):
        grade['multiply'].setExpression(
            '1+(parent.gain-1)*parent.use_bright*parent.amount', i)
    sat['saturation'].setExpression(
        '1+(parent.sat_ratio-1)*parent.use_sat*parent.amount')

    hue_knob = next((k for k in hsv.knobs()
                     if 'hue' in k.lower() and 'rot' in k.lower()), None)
    if hue_knob:
        hsv[hue_knob].setExpression(
            'parent.hue_shift*parent.use_hue*parent.amount')
    else:
        nuke.warning('Could not find the hue rotation knob in HSVTool. Please check the knob list.')

    dis['which'].setExpression('parent.mix_all')
    sw['which'].setExpression('parent.do_merge')

    g.end()

    # ---------- Group UI ----------
    g.addKnob(nuke.Tab_Knob('tab', 'Auto Color Match'))
    # the button script imports the module so it can call the function
    g.addKnob(nuke.PyScript_Knob(
        'analyze', 'Analyze (current frame)',
        'import auto_color_match; auto_color_match.analyze_color_match(nuke.thisNode())'))
    # Amount and Mix each take a full line (STARTLINE) so the sliders are long
    k = nuke.Double_Knob('amount', 'Amount')
    k.setFlag(nuke.STARTLINE)
    g.addKnob(k)
    k.setRange(0, 1)
    k.setValue(0.6)
    k = nuke.Double_Knob('mix_all', 'Mix')
    k.setFlag(nuke.STARTLINE)
    g.addKnob(k)
    k.setRange(0, 1)
    k.setValue(1)
    # the four checkboxes sit on one new line below Mix (STARTLINE on the first only)
    for i, (name, label) in enumerate((('use_bright', 'Brightness'),
                                       ('use_sat', 'Saturation'),
                                       ('use_hue', 'Hue'),
                                       ('do_merge', 'Auto Merge'))):
        k = nuke.Boolean_Knob(name, label)
        if i == 0:
            k.setFlag(nuke.STARTLINE)
        g.addKnob(k)
        k.setValue(True)
    g.addKnob(nuke.Text_Knob('div', 'Analysis result'))
    for name, val in (('gain', 1.0), ('sat_ratio', 1.0), ('hue_shift', 0.0)):
        k = nuke.Double_Knob(name, name)
        g.addKnob(k)
        k.setValue(val)

    return g


# ---------- Menu registration ----------
def register_menu():
    m = nuke.menu('Nuke').addMenu('MyTools')
    m.addCommand('Auto Color Match',
                 'import auto_color_match; auto_color_match.create_auto_color_match()',
                 'ctrl+alt+m')
