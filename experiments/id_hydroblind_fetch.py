"""Use the pinned #2149 reader for six additional ZIP members."""
from hashlib import sha256
from pathlib import Path
import runpy
import sys

reader = Path(sys.argv[1])/"id_externalpanel_fetch.py"
assert sha256(reader.read_bytes()).hexdigest()=="eef0135fb0ea84771d42acd1cc0ad0f4f44fb036a412aa58057f9cd83f98f8c8"
module = runpy.run_path(str(reader))
module["entries"][:] = [
    (9,"20240512_092700",338951776,1874038,3599134278),
    (10,"20240512_092700",359152713,4855248,2655437730),
    (11,"20240512_095600",403236554,2006109,3325855249),
    (12,"20240512_095600",430899946,5047611,470246878),
    (15,"20240613_125700",502119730,2602012,32090029),
    (16,"20240613_125700",543365353,9127722,79955002),
]
module["fetch"](Path(sys.argv[2]))
