"""HR-038, second test: does Redux take a NEW rule, written by us as plain TEXT and put where the game keeps its compiled copy?

    python redux_text_rule_test.py <original pc_arch_scripts.bin> <changed copy.bin>

What it does: takes the game's own TEXT of the main menu's lamp (data/scripts/.../main_menu_lights.nut), adds a small function of our own
at its top and lets that function work out the lamp's colour (6, 0, 6: MAGENTA), and puts this text in place of the COMPILED copy the
64 bit game runs (data/scriptsbin64/...). A number changed in place could not do this: the function is new code, so only the game's own
compiler, at load, can have made it run.

Why it should work (note 2026-12-31): the game's one loader takes text or compiled alike (read in hr.x64.exe), and the game itself ships
two text files in that folder (main/common/const.nut, cppconst.nut).

ONE START of hr.x64.exe with the changed copy in the original's place (the original kept beside it, same hash put back after):
    the lamp is MAGENTA                         -> new rules as text work: no compiler of our own is needed
    the lamp is TURQUOISE as always             -> the file was not taken from there (look for a cache; try s_scripts_compiled_use "0")
    an error box or no menu                     -> the text was read but not accepted in that place: read the box's words
The copy differs from the original in exactly one file; that is checked before this ends."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from redux_bin import listing, read  # noqa: E402
from redux_put import put, sha  # noqa: E402

FILE = "gameplay/base_templates/misc/main_menu_lights.nut"
OLD = b"Color = ::Vector( 0.407843, 0.901961, 0.839216 )"
NEW = b"Color = ::Vector( ours_times( 2.0, 3.0 ), 0.0, ours_times( 1.5, 4.0 ) )"
OURS = b"// HR-038 test: a rule of our own, as text\r\nlocal ours_times = function( a, b )\r\n{\r\n\treturn a * b;\r\n}\r\n\r\n"


def changed_text(text):
    n = text.count(OLD)
    if n < 1:
        raise SystemExit("the lamp's colour is not in the text as it was found: nothing made")
    return OURS + text.replace(OLD, NEW), n


if __name__ == "__main__":
    src, dst = sys.argv[1:3]
    files, base = listing(src)
    text = read(src, next(x for x in files if x[0] == "data/scripts/" + FILE), base)
    ours, n = changed_text(text)
    differ = put(src, dst, {"data/scriptsbin64/" + FILE: ours})
    assert differ == ["data/scriptsbin64/" + FILE], differ
    print("the lamp's colour replaced %d time(s); the text is %d bytes where the compiled copy was %d" % (
        n, len(ours), next(x for x in files if x[0] == "data/scriptsbin64/" + FILE)[1]))
    print("files that differ: %s" % differ)
    print("original %s  changed %s" % (sha(src)[:16], sha(dst)[:16]))
